# v8 live render attempt — 17 December 2026

The user authorized “Authorize v8 live rendering” for the bounded v8 protocol.
The controller's required reply label was recorded with the original user wording
in the authorization reference. The allowance was consumed once.

## Outcome

- Contract: ab41ece477fa083908deff8e96cd69a9f164dbd05b5c90e958e868a905d095e8
- qr-p01: worker launched, failed at identity validation after one /api/version
  request. The trace records a response hash and the result records ValueError.
- qr-p02: unattempted.
- Render POSTs: 0. Analyst, NeMo and intended completion calls: 0.
- Retries and warmups: 0. Supervisor elapsed 4.969 seconds.
- Native framing and token counts remain unverified.

The code path indicates the returned runtime version did not match the required
0.40.19. The actual version value was not retained, so the exact version cannot
be reported from the evidence. Do not probe again under the consumed allowance.

## Environment recovery

The existing virtual environment pointed at a missing Python installation.
A signed official Python 3.12.10 portable runtime was used with the existing
release-check packages. The offline contract and package checks passed.
No dependency versions or pinned source files were changed.

## Next action

Review the identity mismatch and prepare a separate bounded metadata diagnostic
or environment recovery proposal. Any further server access or model loading
requires a fresh applicable grant. Preserve this failed attempt and the
unattempted denominator. No workflow activation, approval or qualification
was completed.

Evidence: native-observations-v1/summary.json, qr-p01.result.json and
qr-p01.http.jsonl; render-grant.json.
