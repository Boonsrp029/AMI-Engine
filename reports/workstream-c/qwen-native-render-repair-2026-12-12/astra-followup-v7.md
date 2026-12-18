# Authorized Astra follow-up — received text

Reviewer /root/native_render_safety_review, GPT-6.2 Astra. Fresh user grant:
“Authorize one Astra repair follow-up.” Review complete; allowance consumed.
Manifest e92c5b5721d9ce9f01c12ada5b3c59f162d8951b44d64e58a03bd75c78c6a55e.
No edits/tests/model-server requests made by reviewer.

---

**Hold the separate render allowance for contract v7.** The repair closes both v4 findings. A persisted start marker alone can no longer admit a worker. The worker and parent now reject missing messages, malformed usage containers, and nonzero token counts. Two issues remain in the frozen controller.

- **P1 — Case two can start after case one exceeds its 90-second budget.** The parent sets `passed` before writing the terminal marker and closing the pipe. It records the full elapsed time afterward, but the decision to advance checks only the earlier `passed` value. If case one passes validation just before 90 seconds and terminalization crosses the deadline, case two can send its POST. The final summary recognizes the overrun only after that second attempt. Apply the full elapsed-time check before advancing. `00-diagnose_qwen_native_render.py`, lines 269–291.
- **P2 — A worker rejected at admission can consume the admitted worker’s result file.** When lease acquisition fails, `lease` remains `None`, but the `finally` block still writes the exclusive case result. A duplicate invocation during the window before the legitimate worker claims the case can therefore occupy its result path. The admitted worker can subsequently send the authorized POST and fail to persist its observation. Permit canonical result publication only after that worker acquires the lease and wins the exclusive claim. `00-diagnose_qwen_native_render.py`, lines 171–182 and 197–214.

I verified the manifest digest and all 33 snapshot sizes and hashes. The frozen XML records 201 offline passes. This review made zero server calls. Installed render support, native token counts, backend cancellation, and answer quality remain unverified.
