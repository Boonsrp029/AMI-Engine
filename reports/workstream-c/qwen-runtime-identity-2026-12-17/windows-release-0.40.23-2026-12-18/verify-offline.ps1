$ErrorActionPreference='Stop'
$d=$PSScriptRoot
function Read-ChainEvidence($cert,$certs,[datetime]$time,[string]$eku) {
  $chain=[Security.Cryptography.X509Certificates.X509Chain]::new()
  try{
   $pol=$chain.ChainPolicy
   $pol.DisableCertificateDownloads=$true
   $pol.RevocationMode='NoCheck'
   $pol.VerificationTime=$time
   $null=$pol.ApplicationPolicy.Add([System.Security.Cryptography.Oid]::new($eku))
   $pol.ExtraStore.AddRange($certs)
   $valid=$chain.Build($cert)
   $path=@($chain.ChainElements | ForEach-Object {[ordered]@{subject=$_.Certificate.Subject;cert_sha256=$_.Certificate.GetCertHashString('SHA256').ToLowerInvariant()}})
   return [ordered]@{valid=$valid;status=@($chain.ChainStatus|ForEach-Object {$_.Status.ToString()});chain=$path}
  }finally{$chain.Dispose()}
}
function Get-Hex([byte[]]$bytes){[Convert]::ToHexString($bytes).ToLowerInvariant()}
function Get-Stamp([byte[]]$bytes){Get-Hex ([Security.Cryptography.SHA256]::HashData($bytes))}
function Read-SignerEvidence([byte[]]$block,[string]$digest,[string]$oid) {
 $cms=[Security.Cryptography.Pkcs.SignedCms]::new()
 $cms.Decode($block)
 if($cms.ContentInfo.ContentType.Value -ne '1.3.6.1.4.1.311.2.1.4' -or $cms.SignerInfos.Count -ne 1){throw 'Unsupported signed content'}
 $r=[System.Formats.Asn1.AsnReader]::new([ReadOnlyMemory[byte]]$cms.ContentInfo.Content,[System.Formats.Asn1.AsnEncodingRules]::DER)
 $seq=$r.ReadSequence()
 $kind=$seq.ReadSequence().ReadObjectIdentifier()
 $info=$seq.ReadSequence()
 $algorithm=$info.ReadSequence().ReadObjectIdentifier()
 $bound=Get-Hex $info.ReadOctetString()
 $info.ThrowIfNotEmpty();$seq.ThrowIfNotEmpty();$r.ThrowIfNotEmpty()
 if($oid -ne $kind -or $algorithm -ne '2.16.840.1.101.3.4.2.1'){throw "Unsupported digest or content $kind $algorithm"}
 if($bound -cne $digest){throw "Content digest mismatch $bound $digest"}
 $cms.CheckSignature($true)
 $s=$cms.SignerInfos[0]
 if($s.CounterSignerInfos.Count -ne 1){throw 'Expected exactly one signing timestamp'}
 $ts=$s.CounterSignerInfos[0];$ts.CheckSignature($true)
 $stamp=$ts.SignedAttributes | Where-Object {$_.Oid.Value -eq '1.2.840.113549.1.9.5'}
 $t=[Security.Cryptography.Pkcs.Pkcs9SigningTime]::new($stamp.Values[0].RawData).SigningTime
 $signer=Read-ChainEvidence $s.Certificate $cms.Certificates $t '1.3.6.1.5.5.7.3.3'
 $tsa=Read-ChainEvidence $ts.Certificate $cms.Certificates $t '1.3.6.1.5.5.7.3.8'
 $key=$signer.chain[0].cert_sha256+'_'+$tsa.chain[0].cert_sha256
 $chains[$key]=[ordered]@{code_signing=$signer;time_stamping=$tsa}
 return [ordered]@{authenticode_sha256=$digest;digest_match=$true;cms_and_countersignature_verified=$true;timestamp_utc=$t.ToUniversalTime().ToString('o');chain_key=$key;chains_valid_at_timestamp_no_revocation=($signer.valid -and $tsa.valid)}
}
function Read-ImageEvidence([IO.Stream]$stream,[long]$size){
 $fileHash=[Security.Cryptography.IncrementalHash]::CreateHash('SHA256')
 $sigHash=[Security.Cryptography.IncrementalHash]::CreateHash('SHA256')
 $reader=[IO.BinaryReader]::new($stream)
 try{
  $header=$reader.ReadBytes(4096)
  $pe=[BitConverter]::ToInt32($header,60)
  if($header[0] -ne 77 -or $header[1] -ne 90 -or [BitConverter]::ToInt32($header,$pe) -ne 17744){throw 'Invalid PE header'}
  $arch=[BitConverter]::ToUInt16($header,$pe+4)
  $sections=[BitConverter]::ToUInt16($header,$pe+6)
  $opt=$pe+24
  $magic=[BitConverter]::ToUInt16($header,$opt)
  $check=$opt+64
  $sec=switch($magic){523 {$opt+144} 267 {$opt+128} default {throw 'Bad PE magic'}}
  $off=[long][BitConverter]::ToUInt32($header,$sec)
  $len=[long][BitConverter]::ToUInt32($header,$sec+4)
  if(!$off -or $off+$len -ne $size -or $len -gt 1000000 -or $off -lt 4096){throw "Unexpected certificate table $off $len $size"}
  $next=[long][BitConverter]::ToUInt32($header,$opt+60)
  $table=$opt+[BitConverter]::ToUInt16($header,$pe+20)
  $ranges=@(for($i=0;$i -lt $sections;$i++){
    $p=$table+$i*40
    $length=[BitConverter]::ToUInt32($header,$p+16)
    if($length){[pscustomobject]@{start=[BitConverter]::ToUInt32($header,$p+20);bytes=$length}}
  })
  foreach($seg in ($ranges | Sort-Object start)){if($seg.start -ne $next){throw 'Non-contiguous PE sections'};$next+=$seg.bytes}
  if($next -gt $off){throw 'Sections overlap certificate table'}
  $fileHash.AppendData($header)
  $sigHash.AppendData($header,0,$check)
  $sigHash.AppendData($header,$check+4,$sec-$check-4)
  $sigHash.AppendData($header,$sec+8,4096-$sec-8)
  $remaining=$off-4096
  while($remaining -gt 0){
    $n=$stream.Read($buffer,0,[int][Math]::Min([long]$buffer.Length,$remaining))
    if($n -le 0){throw 'Truncated file'}
    $sigHash.AppendData($buffer,0,$n)
    $fileHash.AppendData($buffer,0,$n)
    $remaining-=$n
  }
  $cert=$reader.ReadBytes($len)
  if($cert.Length -ne $len -or $stream.ReadByte() -ne -1){throw 'Size mismatch'}
  if([BitConverter]::ToUInt16($cert,6) -ne 2 -or [Math]::Ceiling([BitConverter]::ToUInt32($cert,0)/8)*8 -ne $len){throw 'Unexpected certificate type or number'}
  $fileHash.AppendData($cert)
  $digest=Get-Hex $sigHash.GetHashAndReset()
  $signature=Read-SignerEvidence ([byte[]]$cert[8..($len-1)]) $digest '1.3.6.1.4.1.311.2.1.15'
  [ordered]@{machine=('0x{0:X4}' -f $arch);sha256=(Get-Hex $fileHash.GetHashAndReset());signature=$signature}
 }finally{$reader.Dispose();$fileHash.Dispose();$sigHash.Dispose()}
}
$buffer=[byte[]]::new(1048576)
$chains=[ordered]@{}
$dir=(Resolve-Path -LiteralPath $d).Path
function Read-InstallerScript([string]$path){
 $x=[Text.UTF8Encoding]::new($false,$true).GetString([IO.File]::ReadAllBytes($path))
 $start=$x.IndexOf('# SIG # Begin signature block',[StringComparison]::Ordinal)
 if($start -lt 4 -or $x.Substring($start-4,4) -cne "`r`n`r`n" -or !$x.EndsWith("# SIG # End signature block`r`n")){throw 'Unexpected script delimiters'}
 $data=($x.Substring($start) -split '\r?\n' | Where-Object {$_ -match '^# [A-Za-z0-9+/=]+$'} | ForEach-Object {$_.Substring(2)}) -join ''
 $hash=Get-Stamp ([Text.Encoding]::Unicode.GetBytes($x.Substring(0,$start-2)))
 Read-SignerEvidence ([Convert]::FromBase64String($data)) $hash '1.3.6.1.4.1.311.2.1.30'
}

$release=Get-Content -Raw -LiteralPath "$d/release.json"|ConvertFrom-Json -DateKind String
$tag=Get-Content -Raw -LiteralPath "$d/tag.json"|ConvertFrom-Json
$commit=Get-Content -Raw -LiteralPath "$d/commit.json"|ConvertFrom-Json
$expected='eaa0a17dfbf61ef062452e45f676c4d8ccc30803'
if($tag.object.sha -cne $expected -or $commit.sha -cne $expected -or !$commit.verification.verified -or $release.tag_name -cne 'v0.40.23' -or $release.id -ne 482269899){throw 'Release metadata mismatch'}
$runs=(Get-Content -Raw -LiteralPath "$d/release-runs.json"|ConvertFrom-Json -DateKind String).workflow_runs
$run=@($runs|Where-Object {$_.head_branch -ceq 'v0.40.23' -and $_.head_sha -ceq $expected -and $_.conclusion -eq 'success'})
if($run.Count -ne 1 -or $run[0].id -ne 49930124498){throw 'Unrecognized workflow'}
$jobs=(Get-Content -Raw -LiteralPath "$d/release-jobs.json"|ConvertFrom-Json -DateKind String).jobs
foreach($id in @(153891271288,153902350582,153910059370)){
 $good=@($jobs|Where-Object {$_.id -eq $id -and $_.run_id -eq $run[0].id -and $_.conclusion -ceq 'success' -and $_.head_sha -ceq $expected})
 if($good.Count -ne 1){throw 'Job mismatch'}
}
$checks=Get-Content -LiteralPath "$d/sha256sum.txt"
$summary=[ordered]@{
 release_id=$release.id;tag=$release.tag_name;commit=$expected;github_commit_verified=$true
 workflow=$run[0].html_url;release_immutable=$release.immutable
 verification='Static data only. SHA-256 over raw files. PE content hash excludes checksum, security directory entry and trailing certificate table. CMS and countersignatures checked. Offline system chain policy at countersigned time, certificate downloads disabled, revocation not checked.'
 local_runtime_observed=$false;source_to_binary_attestation_verified=$false
 assets=@();certificate_chains=$chains
}
foreach($name in @('sha256sum.txt','ollama-windows-amd64.zip','ollama-windows-amd64-rocm.zip','ollama-windows-amd64-mlx.zip','OllamaSetup.exe','install.ps1')){
 $asset=@($release.assets|Where-Object name -CEQ $name)
 if($asset.Count -ne 1){throw "Unexpected release entries for $name"}
 $a=$asset[0]
 if($a.browser_download_url -cne "https://github.com/ollama/ollama/releases/download/v0.40.23/$name" -or $a.digest -cnotmatch '^sha256:[0-9a-f]{64}$'){throw 'Invalid release asset origin or digest'}
 $filename=if($name -in @('install.ps1','OllamaSetup.exe')){$name+'.data'}else{$name}
 $file=Join-Path $dir $filename
 $hash=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
 if($hash -cne $a.digest.Substring(7) -or (Get-Item -LiteralPath $file).Length -ne $a.size){throw "File mismatch $name"}
 if($name -eq 'sha256sum.txt'){
    if($hash -ne '593f6b3974fed20f65f1440b20478c9cb04bc15d957fe8983ad553b041c8f795'){throw 'Incorrect checksum list'}
 }else{
    $entries=@($checks|Where-Object {$_.EndsWith("  ./$name",[StringComparison]::Ordinal)})
    if($entries.Count -ne 1 -or $entries[0] -cne "$hash  ./$name"){throw "Checksum mismatch $name"}
 }
 $attestation=Get-Content -LiteralPath "$d/attestations-$name.json" -Raw | ConvertFrom-Json
 $row=[ordered]@{asset=$name;local_file=$filename;id=$a.id;origin=$a.browser_download_url;bytes=$a.size;sha256=$hash;api_digest_match=$true;checksum_match=$(if($name -ne 'sha256sum.txt'){$true}else{$null});upload_utc=$a.created_at;uploader=$a.uploader.login;attestation_url=('https://api.github.com/repos/ollama/ollama/attestations/sha256:'+$hash);attestation_http_status=[int]$attestation.status}
 if($name -eq 'install.ps1'){$row.signature=Read-InstallerScript $file}
 if($name -eq 'OllamaSetup.exe'){$row.image=Read-ImageEvidence ([IO.File]::OpenRead($file)) $a.size}
 if($name.EndsWith('.zip')){
   $z=[IO.Compression.ZipFile]::OpenRead($file)
   try{
    $names=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $row.members=@(foreach($e in $z.Entries){
     if(!$e.Name){continue}
     if(!$names.Add($e.FullName) -or $e.Length -gt 1500000000){throw "Unexpected ZIP entry"}
     $item=[ordered]@{path=$e.FullName;bytes=$e.Length}
     if($e.FullName -match '\.(dll|exe)$'){
       try{$item.image=Read-ImageEvidence $e.Open() $e.Length;$item.sha256=$item.image.sha256}
       catch{$item.signature_review_error=$_.Exception.Message}
     }
     if(!$item.sha256){
       $stream=$e.Open()
       try{$item.sha256=Get-Hex ([Security.Cryptography.SHA256]::HashData($stream))}finally{$stream.Dispose()}
     }
     $item
    })
   }finally{$z.Dispose()}
 }
 $summary.assets+=$row
 Write-Host "Checked $name"
}
$summary | ConvertTo-Json -Depth 16
