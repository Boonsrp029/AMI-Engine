FROZEN EXCERPT: README.md, lines 1-35. Historical claims remain dated.

> Current status (3 November 2026): **owner-reviewed local analyst pilot; qualification incomplete**. The [v1.69 source-cue change](docs/production/unit-source-cues-v169-2026-11-03.md) passes 1,294 Windows tests and 1,293 Linux tests plus one skip, with clean unchanged dependencies and recovery preserving four cached exports. Its real-model effect is unverified; a [reduced consumed-r07 diagnostic](docs/production/reduced-r07-proposal-v169-2026-11-03.md) is prepared and needs a new grant.
>
> The [retained v1.68 full Docker recipe](docs/production/full-recipe-v168-2026-11-03.md) also passes Linux and recovery checks with all 221 installed package versions unchanged; installation layers were cached, so this is not a fresh install or remote CI.
>
> The [authorized v1.68 batch](docs/production/qualification-v168-findings-2026-11-03.md) passed both development preflights, then stopped at the first held-out case: the raw composer repeated a historical figure in a forecast evidence slot, and strict numeric validation rejected it. **One of twenty held-out cases was attempted; nineteen remain unattempted.** The allowance is closed, and qualification failed. Raw-composer financial reliability remains unverified.
>
> The [owner's r05 v1.66 prose/source acceptance](docs/pilot/owner-acceptance-r05-v166-2026-11-02.md) remains bounded historical evidence. Current changes are local; fresh quality, independent reviewer usage, exact-release remote CI and actual production deployment remain incomplete. See the [readiness matrix](docs/production/readiness.md).

# <img width="1024" height="1024" alt="ami-engine-thumbnail" src="https://github.com/user-attachments/assets/b159db3b-7ba2-4d51-a39f-5b2763799c28" /> Autonomous Market Intelligence Engine

AMI Engine is an experimental, production-oriented portfolio project for evidence-grounded market research. It has a canonical query graph and a separate opt-in local analyst workflow, Databricks Vector Search adapters, structured LLM output, NeMo output policies, a Bronze-to-Silver/Gold Databricks job, and Ragas evaluation recorded in MLflow. The registered PyFunc currently wraps the canonical query graph; it does not host the analyst application's review lifecycle.

A private [bounded-subtask path](docs/concurrency/workstream-a.md) adds explicit dependency plans, read-only branch concurrency, durable progress and an owned-process boundary before composition and safety. It is programmatic and opt-in; the sequential browser workflow remains the default. Offline worker checks do not establish fresh model quality or production readiness; integrated validation status and exclusions are recorded in that document.

“Production-oriented” describes the engineering direction and safeguards in code. This repository has **not** been qualified as production-ready. Four exact public-source drafts are owner-approved/exported, but fresh held-out quality, independent usefulness and external deployment remain unverified. See the active [production evidence matrix](docs/production/readiness.md); local tests and owner edits do not substitute for its operational and quality gates.

## Architecture

```mermaid
flowchart LR
  A[Existing Bronze Delta feed table] --> B[Silver and Gold ETL job]
  B --> C[Silver Delta table]
  C --> D[Databricks Vector Search index]
  Q[Research query] --> R[LangGraph: retrieval]
  D --> R
  R --> S[Structured analysis and brief]
  S --> G[NeMo Guardrails]
  G --> O[Brief or fail-closed error]
  O --> E[Ragas evaluation]
  E --> M[MLflow metrics and artifact]
  B --> T[Gold Delta summary]
```

The checked-in ETL task starts from an existing Bronze table; ingestion from external news, SEC, or market feeds is not included. The vector index and workspace endpoints must already exist or be created by the sync task. The graph uses one canonical `MarketState` in `src/agents/graph.py` and will not generate an answer when retrieval is empty.

