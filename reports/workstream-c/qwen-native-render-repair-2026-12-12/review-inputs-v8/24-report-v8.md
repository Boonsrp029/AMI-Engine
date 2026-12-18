# Native-render v8: follow-up repairs — 12 December 2026

**Offline engineering passes. New source is not yet Astra-reviewed. Actual render,
model quality and production qualification remain unverified and held.**

## Evidence and boundaries

The authorized one-review follow-up is complete. [Astra's received review](astra-followup-v7.md)
confirmed the earlier v4 repairs but held v7 for two concrete controller defects.
The v7 snapshot and its 201-pass evidence remain unchanged. This pass keeps the
same inactive standalone diagnostic, fixtures, model/settings, limits and private
supervision design. No src/application/public API/dependency/approval change.
Root is sole editor; A owns shared runtime integration. No extra delegation or
live operation occurred. HEAD remains `0d74190af44dbdf32b60f6c5c076ca8cb2ead5a8`.

## Small reviewable passes

| Current failure | Structural repair | Validation |
|---|---|---|
| A case passed at 89 seconds could cross 90 during terminalization, yet release case two. | Recheck the full case/global elapsed budget after closing the marker, lifeline and cleanup, before recording success or advancing. Retain explicit deadline failure and unattempted roster. | Fixed clock advances two seconds on terminal write; only first case launches and is failed; second remains unattempted. |
| A duplicate rejected before admission could write the canonical result file. | Canonical publication requires both successful live-lease acquisition and the exclusive claim. Rejected/claim-losing workers return nonzero without occupying the result file. Always release an acquired lease. | Inject a rejected duplicate just before the legitimate claim; legitimate worker alone publishes. Separate lost-claim test confirms no HTTP/result and one lease release. |

See [minimal v7-to-v8 delta](v7-to-v8.diff), [full patch](repair-v8.diff), and
[original red evidence](v7-reproduced.xml). Both new review findings reproduced
before repair (two failures); those results are retained, not regraded.

## Validation

- 86 controller/supervision checks passed before the additional lost-claim test.
- **204 combined offline tests passed**, 71 existing NeMo deprecation warnings,
  25.69 seconds. Scope: native-render controller, supervision helper, Qwen safety
  handoff and qualification integration. [JUnit](v8-integrated.xml).
- Synthetic Windows children test process/pipe ownership; services use fixed
  responses/mocks. These checks do not establish server cancellation or inference quality.
- [Socket-blocked default inspection](socket-blocked-v8.txt) passes; no live grant,
  output directory, render POST, model-server request, NeMo call or activation.
- `git diff --check` passes. No current full-suite/Linux rerun is claimed.
- [Preservation](preservation-v8.json): original 28 snapshot files, seven referenced
  core files, four dependency manifests and five original owner records match.
  Prior pip-check evidence is retained; no package installation/change occurred.

## Frozen proposal and remaining gates

Contract v8: **ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8**, 17 pinned execution inputs. v7 remains retained
and unexecuted; input changes make it ineligible. Fixtures remain unchanged.
Proposed budget remains two ordered render-only requests, second gated; sixteen
identity requests; zero intended completions, analyst or NeMo calls. Each POST
has max_tokens32 as an error bound (64 total if debug is unsupported). Model
loading is possible; it requires a separate explicit future allowance. No retries,
warmups, download, creation, configuration or unload. Ninety seconds per complete
case, original 190-second global wait cutoff plus five-second cleanup within195.
Stop on first failure and retain the exact attempted/unattempted denominator.

Current-runtime support, sampled native framing, native token counts, actual judge
controls, fresh workflow quality/category gates, source adjudication and production
qualification remain separate. Even two successful render observations cannot
satisfy the native-token runtime-parity report schema or complete the Goal.
Preserve r07, consumed failures, reserved facts, historical judgments and exports.

## Human review

No numerical owner scoring/source adjudication is needed for these synthetic
controller failures. The immediate decision is one fresh read-only Astra safety
follow-up on the changed snapshot, not a model-execution grant. The completed
review cannot authorize review of later edits. Only after static findings close
should a specific server/model-loading/render allowance be prepared. Future actual
briefs still require source/wording adjudication and exact-revision approval/export.
