**Contract v8 is ready for a separate render-only allowance request.** Both v7 findings are closed. I found no remaining defect in the reviewed supervision or response checks that would block that request.

- **P1 closed.** The parent measures case time after writing the terminal marker, closing the pipe, and attempting cleanup. An overrun marks the case failed before the loop can release case two. The regression covers a worker finishing at 89 seconds followed by two seconds of terminalization. Frozen controller lines 275–294.
- **P2 closed.** A worker can publish the canonical result only after it acquires a live lease and wins the exclusive claim. A rejected duplicate cannot occupy the result path. A worker that loses the claim releases its lease before exiting and sends no HTTP request. Frozen controller lines 176–187 and 209–217.

I verified the manifest digest and all 37 snapshot sizes and hashes. The frozen XML records 204 offline passes with zero failures, errors, or skips. This static review made zero server calls.

The proposed allowance covers up to two ordered render POSTs and 16 identity reads, with possible model loading and a 32-token output cap per POST if the server ignores the render flag. Live execution still requires explicit authorization. Installed render support, native token counts, backend cancellation, and answer quality remain unverified.
