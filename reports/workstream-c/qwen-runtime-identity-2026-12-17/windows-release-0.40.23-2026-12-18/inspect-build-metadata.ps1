$ErrorActionPreference='Stop'
$d=$PSScriptRoot
function Read-BackendVersion([byte[]]$b) {
 $pe=[BitConverter]::ToInt32($b,60); $opt=$pe+24; $n=[BitConverter]::ToUInt16($b,$pe+6)
 $table=$opt+[BitConverter]::ToUInt16($b,$pe+20)
 function Get-FileOffset([long]$rva){
  for ($i=0;$i -lt $n;$i++){
   $p=$table+$i*40
   $offset=$rva-[BitConverter]::ToUInt32($b,$p+12)
   if($offset -ge 0 -and $offset -lt [BitConverter]::ToUInt32($b,$p+16)){return $offset+[BitConverter]::ToUInt32($b,$p+20)}
  }
  throw 'Invalid section boundary'
 }
 $export=Get-FileOffset ([BitConverter]::ToUInt32($b,$opt+112))
 $count=[BitConverter]::ToUInt32($b,$export+24)
 $fn=Get-FileOffset ([BitConverter]::ToUInt32($b,$export+28))
 $names=Get-FileOffset ([BitConverter]::ToUInt32($b,$export+32))
 $ord=Get-FileOffset ([BitConverter]::ToUInt32($b,$export+36))
 $base=[int64][BitConverter]::ToUInt64($b,$opt+24)
 for ($j=0;$j -lt $count;$j++){
   $pos=Get-FileOffset ([BitConverter]::ToUInt32($b,$names+$j*4))
   $nm=[Text.Encoding]::ASCII.GetString($b,$pos,[Math]::Min(80,$b.Length-$pos)).Split([char]0)[0]
   if($nm -match '^LLAMA_(BUILD_NUMBER|COMMIT|BUILD_TARGET|COMPILER|BUILD_COMMIT)$'){
    $ix=[BitConverter]::ToUInt16($b,$ord+$j*2)
    $raw=Get-FileOffset ([BitConverter]::ToUInt32($b,$fn+$ix*4))
    $val=[BitConverter]::ToInt32($b,$raw)
    if ($nm -ne 'LLAMA_BUILD_NUMBER'){
       $ptr=Get-FileOffset ([int64][BitConverter]::ToUInt64($b,$raw)-$base)
       $val=[Text.Encoding]::ASCII.GetString($b,$ptr,100).Split([char]0)[0]
    }
    [ordered]@{name=$nm;offset=$raw;value=$val}
   }
 }
}
function Read-GoBuildInfo([byte[]]$b) {
 $text=[Text.Encoding]::Latin1.GetString($b)
 $marker=[char]255+' Go buildinf:'
 $idx=$text.IndexOf($marker,[StringComparison]::Ordinal)
 if($idx -lt 0 -or $idx%16 -or $b[$idx+15] -ne 2){throw 'Go metadata marker absent or unsupported'}
 $mem=[IO.MemoryStream]::new($b,$false)
 $read=[IO.BinaryReader]::new($mem)
 try{
  $mem.Position=$idx+32
  $compiler=$read.ReadString()
  $len=$read.Read7BitEncodedInt()
  if($len -lt 32 -or $len -gt 1000000){throw 'Unexpected module size'}
  $block=$read.ReadBytes($len)
  $str=[Text.Encoding]::UTF8.GetString($block,16,$len-32)
  $out=[ordered]@{offset=$idx;compiler=$compiler}
  foreach($line in ($str -split "`n")){
    $parts=$line -split "`t"
    if($parts[0] -eq 'path'){$out.path=$parts[1]}
    if($parts[0] -eq 'mod'){$out.module=$parts[1];$out.version=$parts[2]}
    if($parts[0] -eq 'build' -and $parts[1] -cmatch '^(GOOS|GOARCH|vcs|vcs.revision|vcs.time|vcs.modified)=(.*)$'){$out[$Matches[1]]=$Matches[2]}
  }
  return $out
 }finally{$read.Dispose()}
}
$manifest=Get-Content -Raw -LiteralPath "$d/verification.json"|ConvertFrom-Json -DateKind String
$compare=Get-Content -Raw -LiteralPath "$d/llama-backend-comparison.json"|ConvertFrom-Json
$source=Get-Content -Raw -LiteralPath "$d/source-manifest.json"|ConvertFrom-Json
if ($source.commit -cne $manifest.commit -or $source.llama_cpp_tag -cne 'b13269' -or $compare.url -cne 'https://api.github.com/repos/ggml-org/llama.cpp/compare/b13269...467be7e23' -or $compare.status -cne 'identical' -or $compare.base_commit.sha -cne '467be7e230bcba3ba9464fd6b3e594b3c6ed1beb'){throw 'Backend source reference mismatch'}
foreach($arch in 'amd64'){
 $a=$manifest.assets|Where-Object asset -CEQ "ollama-windows-$arch.zip"
 $z=[IO.Compression.ZipFile]::OpenRead((Join-Path $d $a.asset))
 $entry=[ordered]@{package=$a.asset;sha256=$a.sha256;expected_images=@();other_machine_fields=@()}
 try{
  foreach($member in $a.members){
    if(!$member.image){continue}
    $image=$member.image
    $machine=if($arch -eq 'amd64'){'0x8664'}else{'0xAA64'}
    if($image.machine -cne $machine){$entry.other_machine_fields+=@([ordered]@{path=$member.path;machine=$image.machine;sha256=$member.sha256})}
    if($member.path -cnotin @('ollama.exe','lib/ollama/llama-server.exe','lib/ollama/libllama-server-impl.dll','lib/ollama/libllama-common.dll','lib/ollama/libllama.dll')){continue}
    $s=$z.GetEntry($member.path).Open()
    $m=[IO.MemoryStream]::new()
    try{$s.CopyTo($m);$bytes=$m.ToArray()}finally{$s.Dispose();$m.Dispose()}
    $sig=$image.signature
    $hash=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
    if($hash -cne $member.sha256 -or $image.machine -cne $machine -or !$sig.cms_and_countersignature_verified -or !$sig.digest_match -or !$sig.chains_valid_at_timestamp_no_revocation){throw 'Image verification mismatch'}
    $row=[ordered]@{path=$member.path;machine=$machine;bytes=$bytes.Length;sha256=$hash;timestamp_utc=$sig.timestamp_utc;signer_sha256=$sig.chain_key.Split('_')[0]}
    if($member.path -ceq 'ollama.exe'){
      $go=Read-GoBuildInfo $bytes
      if($go.'vcs.revision' -cne $manifest.commit -or $go.'vcs.modified' -cne 'false' -or $go.version -cne $manifest.tag -or $go.GOARCH -cne $arch -or $go.GOOS -cne 'windows' -or $go.module -cne 'github.com/ollama/ollama'){throw 'Go metadata mismatch'}
      $row.go_build_info=$go
    }
    if($member.path -ceq 'lib/ollama/libllama-common.dll'){
      $exports=@(Read-BackendVersion $bytes)
      $commit=($exports | Where-Object name -ceq 'LLAMA_COMMIT').value
      if ($commit -cne '467be7e23' -or !$compare.base_commit.sha.StartsWith($commit)){throw 'Backend metadata mismatch'}
      $row.backend_exports=$exports
      $row.backend_source_tag=$source.llama_cpp_tag
      $row.backend_source_commit=$compare.base_commit.sha
    }
    $entry.expected_images+=$row
  }
  if($entry.expected_images.Count -ne 5){throw 'Incomplete key components'}
  $entry
 }finally{$z.Dispose()}
}
