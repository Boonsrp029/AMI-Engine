# Native-render review repairs — 12 December 2026

**Offline engineering validated; repaired-source safety review and actual execution
remain held. The actual-generation quality Goal is incomplete.**

## Current source and scope

Resumed the SAME interrupted Astra review under its existing grant. That review
is complete and held contract v4 for two concrete defects. See
[received findings](astra-review-verbatim.md). No replacement reviewer was spawned.

Root changed only the inactive native-render controller/tests and added the private
stdlib supervision helper/tests. Default sequential workflow, public APIs,
model parameters, dependency constraints, stored review/export guarantees and
historical judgments remain unchanged. Initial checkout was clean on main at
`0d74190af44dbdf32b60f6c5c076ca8cb2ead5a8`; no commit/push/deployment performed.

## Passes and evidence

| Finding | Repair | Offline evidence |
|---|---|---|
| P1: persistent marker could admit a later worker after parent failure/deadline | Parent checks original budget before admission, sends a private one-message nonce through its anonymous stdin pipe and retains it until the owned child exits. Child binds original case/global monotonic deadline, parent process/known venv launcher chain and nonce hash; every request/publication checks the live lease. EOF/deadline watchdog stops an orphan. Parent terminalizes admission and binds the result to its once-only claim. | Old unexpired marker without live supervision rejected before counter/HTTP; creation/preparation failure, cooperative cancellation, closed markers, expired original deadline, parent-handle death, wrong nonce/owner and real Windows venv pipe/EOF checks |
| P2: absent message and false-valued usage could pass and release case two | Require the complete typed render message, explicit empty role/content and null finish reason, plus three integer zero usage fields. Malformed/absent usage is rejected rather than defaulted. Parent independently validates raw response. | Five false-valued usage forms, missing/malformed message, incomplete counts and a forged-success parent bundle rejected; second case unattempted |

The pinned Go debug handler leaves `api.Message` at its zero value; the OpenAI
converter copies that explicit empty role/content. It is not a generated assistant
reply. This stricter envelope matches the pinned source; installed support remains
unverified. No API/library/model migration or extra model call was introduced.

The live-supervisor design accounts for Windows' venv redirector: direct parent
or exactly the authenticated Popen launcher hop is checked. A SYNCHRONIZE-only
handle pins the original supervisor process object; no signal is sent to it.
The capability nonce is never persisted or passed on the command line. It remains
inside the parent's private pipe. The marker stores only its digest. A completed
worker releases its lease; closed/expired admission cannot authorize more requests.

In-flight remote work and abrupt OS/storage failures remain limitations: stopping
a child cannot prove backend cancellation. Hard parent kill may leave partial
artifacts rather than a complete summary; immutable markers/traces and the fixed
roster must be audited without retry. Cooperative cancellation retains the failed
case and exact unattempted denominator. A terminal-marker storage error cannot
skip closing the lifeline or cleaning up the owned child; its failure is retained. Raw worker observations never imply final
qualification, human acceptance or approval/export.

## Validation and preservation

- Seven new red checks reproduced the original findings before repair.
- **201 current offline checks passed**, 71 warnings, 26.73 seconds across the
controller, supervision, safety adapter and qualification integration modules.
The earlier 116-pass and 2,231-pass records remain historical, not relabeled.
- Real subprocess checks use synthetic Python children and OS pipes only. They
perform no model/server access. HTTP/provider checks use fixed responses/mocks.
- `pip check`: No broken requirements found. Same four pinned package versions
as v4; all three requirements files and constraints manifest unchanged.
- Original 28-file snapshot, seven referenced core files and five owner records
(owner CSV plus four approved exports) verified. HEAD unchanged. See
[preservation](preservation.json); Windows path separators normalized for matching.
- Default inspect of v7 passes with socket connect/bind/DNS audit-blocked. No live
grant or actual output directory exists. `git diff --check` passes.

No full suite or Linux/container qualification was rerun: changes are isolated
to the new standalone diagnostic; targeted combined integration covers its new
helpers and existing consumers. No model quality or production qualification is
established by these checks.

## Frozen next protocol

Current source: `contract-v7.json`, SHA-256 **77aedd0c564b5177679df5552b1ea48e83c69b2377f4ade9a5ac58513711526c**.
Older unexecuted contracts remain retained and ineligible after input changes;
no actual attempt or model test was retried. Fixtures remain byte-identical to
v4: two synthetic full prompts with offline counts 207/230 (+32 reserve).
All 17 execution inputs and installed package versions are pinned.

Same proposed budget: two ordered render-only POSTs, second gated, at most
16 identity requests, zero intended completions/analyst/NeMo calls. Each POST
retains the max_tokens32 error bound (64 across both if an unsupported server
unexpectedly generates). Rendering can load the existing model; such access is
not authorized here. No creation/download/configuration/unload/warmup/retry.
Ninety seconds per case including preparation; original 190-second global wait
cutoff plus five-second owned cleanup within the declared 195-second budget.

The proposed observations cannot satisfy the accepted native-token runtime-parity
report schema. Even two frame passes prove sampled framing only. Native counts,
judge/source controls, fresh workflow pool and category gates need later frozen
protocols/grants. Preserve r07, every consumed failure and reserved-source records;
no benchmark/reference or owner judgment is replaced by this technical repair.

## Manual review and next action

No owner source scoring is needed for synthetic transport failures. Future actual
briefs require source/wording adjudication and exact stored-revision approval.
A fresh explicit grant is required for one read-only Astra follow-up on the new
supervision/validation source. Existing review allowance is consumed. No more
agents or actual render calls are authorized. Prepare that review first; address
findings before requesting a separate live server/model-loading/render budget.
