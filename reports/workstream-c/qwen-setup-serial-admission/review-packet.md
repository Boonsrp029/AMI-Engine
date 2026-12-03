# Corrected Qwen setup admission — setup only

Contract SHA-256: `161f974f54c3aa18a49b277e3d25f9929fe97ee9837832a425ff337288e4688c`.
The [contract](setup-contract.json) pins 156 files and copied snapshots. The [setup plan](setup-plan.json) retains the previously reviewed model definition and target.

The previous launch failed before admission because the assistant started the verifier while a separate grant-recording process was still running. Zero model creation commands, model-server requests and inference requests occurred. That failed allowance remains closed, with its original source and failure receipt preserved.

## Concrete repair and offline evidence

The new launcher records the direct grant and closes its file, then invokes the pinned setup engine synchronously inside that same process. No independent writer process is used. An exclusive claim prevents duplicate launches and fences partial grants or interrupted setup. Exceptions before engine admission receive a durable failure record. A returned engine result without terminal evidence fails closed.

Twenty-one targeted tests passed, with seven existing NeMo deprecation warnings. They exercise missing/old grants, complete grant before engine invocation, duplicate and partial admission, engine exceptions, missing terminal evidence, mocked target/base preconditions, creation timeout cleanup, successful post-creation metadata verification, and prior Qwen configuration/transport checks. All CLI/model-server responses in those tests were mocked. No creation, inference, downloads or model loading occurred. No broad application or Linux result is claimed.

## Requested action and limits

Authorize one creation command for **ami-qwen3.5-judge-4k**, using the unchanged reviewed definition inheriting the pinned local **qwen3.5:9b** base. It sets context 4096, temperature 0.001 and prediction limit 32. Explicit no-thinking control remains a future request setting, already tested offline; setup itself performs no request for a model answer.

First check all pinned inputs, CLI version, base identity, required local layers and target absence. Never overwrite a target. Pin the process endpoint to loopback. Use only read-only metadata endpoints around the one creation command; verify the actual derived digest, base model/projector/template layers and exact inherited/overridden parameters afterward.

Budget: **one creation command**, **60 seconds** for it, up to **five seconds cleanup**, and **95 seconds total** including admission/metadata checks. **Zero inference calls and zero retries.** No warmup, load/unload, pull/download, deletion, dependency changes, application activation, publication or deployment. Stop and preserve uncertain target state on any failure; do not retry or delete a possibly created tag. The standing shared-usage pause threshold remains applicable.

After successful setup, prepare the exact derived-model diagnostic identity and obtain a separate grant before running any seven-case checks. This setup allowance cannot run those cases, the analyst workflow or twenty-case qualification. Actual Qwen quality, GPU fit, latency, owner adjudication and production qualification remain incomplete.

No manual source scoring is needed for setup. Named-model safety/final integration review remains pending before active policy changes. This local tag setup does not activate Qwen in AMI.

Proposed direct grant: **Authorize corrected local Qwen judge setup only**.
