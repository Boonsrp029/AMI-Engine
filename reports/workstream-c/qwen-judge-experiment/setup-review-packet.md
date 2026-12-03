# Qwen judge experiment — offline preparation and setup decision

Your choice authorized offline preparation. It has created no model, loaded no weights and made no model-server requests. Analyst generation, active NeMo configuration, strict verdict handling, source validation, approval/export and dependencies remain unchanged.

**Offline evidence:** 30 targeted tests passed with 24 existing NeMo deprecation warnings. Mocked HTTP requests preserve the full fact-check prompt and send the proposed judge tag, temperature 0.001, completion limit 32 and `reasoning_effort: none`. Both fixed YES and NO responses pass through the real output flow with the expected unchanged acceptance/blocking. These are engineering contracts, not actual Qwen quality evidence.

The [candidate model definition](Modelfile.candidate) inherits `qwen3.5:9b` and sets context 4096, temperature 0.001 and prediction limit 32. The base selected-manifest digest read from local files is `56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90`. The envelope manifest, selected child manifest and small metadata blobs were hashed. Large weight files were checked by declared digest references and file size; their bytes were not rehashed. No server identity is claimed from this file inspection.

Inherited defaults include presence penalty 1.5, top-k 20 and top-p 0.95. They will be recorded rather than silently treated as matching Llama. Context limit and thinking control are explicit parts of this proposed judge configuration. GPU fit, response latency, absence of hidden thinking and factual reliability still require separately authorized actual measurements. No advertised maximum context will be allocated.

## Proposed setup-only action

Contract SHA-256: `e436c8f993dadabb9ccf3d65f97deaeb976b94e8709a842961daa1764db68cbc`. The [setup contract](setup-contract.json) pins 147 files and copied snapshots. The [exact setup plan](setup-plan.json) defines preconditions and limits.

Run exactly one local command to create `ami-qwen3.5-judge-4k` from the reviewed model definition, with the subprocess endpoint pinned to loopback. First verify the pinned files, CLI version, server base digest, required local layers and target absence. Abort if the target already exists; do not overwrite it. No downloads, quantization, inference, warmup, model loading/unloading or deletion are included.

Maximum one model-creation command, 60 seconds for it, up to five seconds cleanup and 95 seconds total including metadata checks. Zero retries. Afterward capture the actual derived digest and verify the 4K parameters and inherited layer identities using read-only local metadata. Any failure closes the allowance; preserve uncertain creation state and do not retry or remove the tag automatically.

Setup does not establish GPU fit or quality. It does not run any of the seven fixtures or activate the judge in AMI. After successful identity verification, finish the diagnostic worker and freeze a new inference contract with a separate direct grant. The same seven development facts remain reserved for that comparison; no failed Llama output is regraded. Full analyst workflows, the twenty-case pool and production qualification remain separately gated.

## Human review

No source scoring is needed for setup and plumbing. The requested named-model safety/final integration review remains pending before active policy changes. Later assessable analyst outputs still require owner source/wording adjudication, and stored approval/export remains exact-revision-specific.

To authorize only this local setup, reply **Authorize local Qwen judge model setup only**. This excludes generation, Ragas, hosted inference, Databricks, runtime activation, publication, deployment and reviewer contact.
