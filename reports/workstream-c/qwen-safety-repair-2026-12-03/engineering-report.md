# Qwen safety adapter — offline review repairs, 3 December 2026

Status: inactive C prototype repaired offline; integration and actual quality
qualification remain pending. Goal remains active and incomplete.

## Baseline and ownership

Checkout began clean at commit `452089c`. `baseline.json` records SHA-256 for
8,756 tracked files before editing. The root AGENTS.md, README, readiness matrix,
current source, installed framework source and frozen Astra review were read.
C owns only its private Qwen adapter/helper, associated tests and handoff. No
parallel worker or new reviewer was launched. A retains runner/qualification,
ledger/store, counter and shared integration ownership.

## Reproduction and repairs

`review-regressions-before.xml` retains four deliberately failing offline tests,
one per Astra finding. Each failure demonstrated the original defect: shortened
prompt still accepted, resident digest ignored, observed NO overridden by a
positive rail, and HTTP client environment routing left enabled by default.

The repaired source binds the entire pinned-policy prompt before admission;
requires correct resident digest and exact usable context, with cold-before and
resident-after rules; requires an observed valid strict-positive completion in
addition to rail acceptance; and uses an instance-owned native client with
environment routing/redirects disabled, a fixed local route, no credentials,
zero retries and direct HTTP 200 only. No model settings, source rubric,
dependencies or default workflow behavior changed.

`adapter-repair.xml` records the first 30 passing adapter checks. After adding
boundary regressions, `guard-repair.xml` records **59 passed**, 50 existing NeMo
deprecation warnings, 15.01 seconds, terminal exit 0, for:

```
.venv-pilot-clean/Scripts/python.exe -m pytest -q tests/test_qwen_safety_handoff.py tests/test_guardrail_grounding.py --basetemp .pytest-tmp/qwen-review-final --junitxml reports/workstream-c/qwen-safety-repair-2026-12-03/guard-repair.xml
```

Additional checks cover UTF-8/multiline/CRLF inputs, policy-label text and literal
Jinja syntax inside evidence, omitted trailing source material, foreign/missing
resident data, contradictory rail/response observations, separate instances,
hostile proxy/key environment, redirect/error responses, no retry and owned HTTP
client cleanup. The production construction path uses a mocked HTTP transport;
no sockets/model endpoints are used. Synthetic token receipts are test fixtures,
not evidence that Qwen admission is implemented.

These targeted checks are appropriate to the inactive isolated repair. No new
full integrated suite, Linux image, cache-free install or remote CI is claimed.
See `integrity.json` for byte-level preservation and `repair-manifest.json` for
the repaired snapshot. Existing failed tests and experiment outcomes are retained.

## Evidence boundaries and next action

- Offline engineering: four findings reproduced and repaired, targeted checks
  pass. This repaired revision has not had a second independent Astra review.
- Actual model quality: no new inference. The previous seven standalone Qwen
  passes remain historical development evidence for their own contract only.
- Human acceptance: no new analyst output or policy approval is recorded.
- Production qualification: incomplete; the profile stays inactive.

A's exact next step is to implement/pin the real Qwen tokenizer and chat-template
counter, verify full-prompt admission including special-token overhead and
boundary parity, then integrate an explicit qualification-only profile through
the owned runner. Preserve analyst/judge identity separation, partial diagnostics,
claim/unit/subtask provenance and exact guarded revision. Run targeted integration
and one combined offline check after that change. A new review of that integrated
revision, owner policy decision and applicable bounded workflow grant precede
actual calls. No retry/qualification allowance is open now.

No manual numerical scoring or source review is requested for these engineering
tests. Later actual assessable outputs require source/wording adjudication;
approval/export still applies only to an exact stored revision. See the updated
`docs/concurrency/c-qwen-safety-handoff.md` for concrete ownership and gates.
