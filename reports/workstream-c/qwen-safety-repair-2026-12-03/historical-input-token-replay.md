# Historical server-token comparison — offline replay

The current private Qwen counter was run on the seven exact request prompts
retained by the previously authorized Qwen date-binding diagnostic. Each trace
hash was checked against that diagnostic's findings record before use. The
counter's framed input-token totals match the retained server-reported
`input_tokens` in **7/7 traces**, with **zero difference in every case**.

Structured record: `historical-input-token-replay.json`. Historical contract:
`a30a1300b47795c9e7e5c2727edd0c7b3a7f4d111756f90a98bcbe815dd1391e`.

This is an offline calculation over old evidence. It makes zero server/model
requests, does not rerun or rejudge outputs, and does not change the historical
diagnostic's status or owner acceptance. The traces captured the NeMo-call
boundary, not the HTTP wire. The comparison uses reported aggregate input-token
counts; it does not prove identical native token IDs or cover all possible inputs.

The result strengthens evidence that the counter's framing/counting assumptions
agree with that recorded runtime for these seven inputs. It does not establish
the current installed server/runner version, a new model-quality success, native
token-ID parity, the A-integrated path or production readiness. Keep those gates
open. The v3 review and subsequent 134-test offline repair remain separate records.
