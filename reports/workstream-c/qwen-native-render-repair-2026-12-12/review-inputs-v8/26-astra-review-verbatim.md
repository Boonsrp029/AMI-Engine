# Completed authorized review — received text

Reviewer: /root/native_render_safety_review, GPT-6.2 Astra. Same interrupted review
resumed under the existing grant, now complete. Frozen manifest:
49530e22c6ed42aa0da4805303313149b6a994e397c5c5a846ec12da341f3729.
No tests, edits or model/server requests were made by the reviewer.

---

**Hold the render-only allowance for contract v4.** Two findings affect the decision to send a request.

- **P1 — Worker admission can outlive the parent’s deadline.** The parent writes the case’s start marker before checking its remaining launch budget. If preparation exhausts that budget or process creation fails, the marker survives. The worker accepts that marker and grant without checking expiry or whether the parent still supervises it. A later worker invocation can therefore send the render POST after the parent recorded failure. Bind the worker claim to a live supervisor and the original absolute deadline. Frozen controller lines 153–157, 216–225, 249–252.
- **P2 — A malformed response can authorize the second POST.** The validator substitutes an empty object for a missing `message` and for any false-valued `usage`. A response with the expected frame, `choices: [{}]`, and `usage: []` passes. The parent calls the same validator, so it can record success and release case two without a valid assistant message or usage record. Require the expected message structure and validate the type of any supplied usage value before checking its counts. Frozen controller lines 101–109, 193–202, 235.

I verified the manifest and all 28 snapshot hashes. The frozen XML records 116 offline passes. The pinned local handlers return the debug frame before completion dispatch. This review made zero server calls. Installed extension behavior, native token counts, and answer quality remain unverified.
