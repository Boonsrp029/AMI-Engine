# Integrated Qwen review repairs — 8 December 2026

Status: code repairs, offline framework validation and post-test preservation passed. Authorized Astra review confirms the P1/P2 repairs; P3 retention limits are documented and tested. Actual generation
and activation remain held. This report does not declare the quality Goal complete.

## Scope, authorization and ownership

Root implemented the three findings in the completed
[authorized integrated Astra review](../qwen-offline-integration-2026-12-03/integrated-astra-review.md)
under the existing offline integration grant. The owner separately authorized one Astra repair review, now complete.
Both review grants are exhausted; no further delegation is authorized. The original 27-file review snapshot
and its manifest remain unchanged; it represents the pre-repair revision.

Public entry points, default sequential operation, model settings, requirements,
constraints, exact-revision review/export controls and historical evidence remain
unchanged. Malformed qualification callbacks intentionally fail earlier.

## Reviewable repair passes

| Finding/current behavior | Structural repair | Validation |
|---|---|---|
| P1: safety could judge another question or write another case's artifact | Bind every typed `LocalSafety` callback to the admitted case ID, exact validated plan question and resolved output directory before Store or identity access | Six mismatches across Qwen/generic profiles, equivalent directory, zero Store/client/guard starts and no misplaced artifacts |
| P2: a contract-only frozen configuration could use a generic callback | Validate the profile/contract pair independently of callback type; retain the existing generic path for both fields missing/null | Four malformed-pair cases, failure persistence and default compatibility |
| P2: an affirmative verdict could survive conflicting prompt-count evidence | Compare positive native input counts with admitted prompt tokens; record and reject contradictions or malformed fields before framework acceptance | YES/NO mismatch, missing/default usage, malformed counts, native parser and cached-token controls |

No extra model call, retry, repair generation or policy change was added.

## Usage semantics and the failed intermediate check

The installed native parser uses absent `usage` as `None`. A nonempty usage
object with no `prompt_tokens` defaults the input count to zero. Those cases are
explicitly `unavailable`, not matches or fabricated zero-token measurements.
A positive integer count is comparable with the admitted complete local prompt.
Cached prompt tokens remain included; they are not subtracted.

The first framework run recorded **114 passed / 1 failed**: an explicit null
input count in a usage object reached NeMo statistics, which cannot add it to an
integer. The final boundary rejects null/noninteger/boolean/negative counts in a
present usage object before returning it to NeMo. It retains raw usage and the
`invalid` status, without repairing the response. Both the failed run and the
passing targeted rerun are preserved.

## Validation

| Check | Result |
|---|---|
| Supplementary stdlib/AST checks | 12 passed; extracted production definitions and installed parser method bodies with inert collaborators, not framework qualification |
| Targeted framework rerun | 115 passed, 69 warnings, 17.67 seconds |
| Full maintained offline suite | 2,231 passed, zero failures/errors/skips, 131 warnings, 505.97 seconds; see `full-offline.txt` / `full-offline.xml` |
| Dependency consistency | `pip check`: No broken requirements found |
| Source syntax | Four changed Python files parsed for Python 3.12 |
| Preservation | Post-test audit: 8,753 of 8,759 baseline files unchanged outside six intended edits; no unexpected changes, missing files or HEAD change; 27 frozen review files and five historical owner records verified |

The original Python launcher failure was **sandbox access denial**, not a missing
installation. The owner confirmed the path; the same installed Python 3.12.10 and
existing virtual environment work with the required tool permission. No Python
reinstallation, package installation, venv rewrite or dependency change occurred.
`framework-attempt.txt` retains the misleading raw launcher message. The earlier
`integrity.json` contains that initial diagnosis; the correction here and final
integrity record supersede that environment interpretation only.

## Separate gates and manual review

| Area | Current state / required action |
|---|---|
| Offline engineering | Current Windows offline checks passed; historical 2,206 passes are separate. No new Linux/container run is claimed |
| Final integrated review | One authorized Astra review completed against the 40-file snapshot; P1/P2 closed; P3 handled by the recommended documentation limit and two focused tests, without another review |
| Actual model quality | No actual AMI generation or model-server requests in this pass; generation remains held |
| Runtime parity | Verified-origin current native framing/token-count evidence still required under its own applicable authorization |
| Owner source/wording acceptance | Historical judgments preserved; no new generated brief exists to score in this pass |
| Approval/export | Still requires human approval of the exact stored revision; no approval/export performed |
| Production qualification | Independent usage, target-environment and operational evidence remain separate and incomplete |

Technical failures need engineering diagnosis, not repeated human scoring. Human
source/wording adjudication is required for future assessable actual outputs.
The failed r07 and all later consumed failures stay failed development evidence;
reserved facts are not substituted or silently regraded.

## Exact next step

The authorized repair review is complete. Prepare the next frozen native-runtime
parity/development protocol with verifiable evidence origin and explicit budgets.
The profile cannot use a fabricated report or synthetic tests as native proof.
The [review packet](review-authorization.md) and [attributed review](astra-repair-review.md)
remain historical authorization/review records, not an open execution grant. Do not start
inference, Ragas, hosted services, Databricks, publication or deployment.
No commits, pushes, alerts or reviewer contact are included.


## Completed repair-review disposition

[Astra's received review](astra-repair-review.md) confirms the three prior P1/P2
findings closed and readiness to prepare the qualification protocol. Its P3 notes
that native `prompt_tokens: null` plus absent/zero `total_tokens` can fail inside
the installed parser before the monitor receives a response. Two new mocked
native-path fixtures both passed (3.95 seconds), retaining an error, one request
start and the post-failure identity check, with no fabricated response/count.

The documentation now limits count retention to successfully parsed responses.
No raw wire-response capture, SDK change or production-code change was introduced.
The 2,231-test full run predates only this documentation update and these two new
fixtures; every reviewed production file remains byte-identical. The two new
cases were run separately; no claim of a new 2,233-case full run is made.

The four original pre-repair hashes are now supplied separately in
`pre-repair-python-hashes.json`, with their original manifest reference, addressing
the review's baseline-verifiability note. The 40 reviewed snapshot files remain
unchanged. See `post-review-integrity.json` for this limited follow-up scope.
No additional owner scoring or human approval/export is required for this
technical/documentation pass. Actual-source/wording adjudication remains required
for future assessable generated outputs.
