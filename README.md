> Latest checkpoint (23 December 2026): **offline Qwen runtime candidate prepared; live qualification remains on hold**. The [Ollama 0.40.23 candidate](reports/workstream-c/qwen-runtime-identity-2026-12-17/candidate-0.40.23-v1/handoff.md) passed 16 offline checks twice with byte-identical reconstruction. The [source review](reports/workstream-c/qwen-runtime-identity-2026-12-17/compatibility-0.40.23-2026-12-18/compatibility-review.md) covers the selected Qwen request path and identifies changed output-limit precedence, runner errors and backend revision. Native rendering and token parity remain unverified.
>
> The [Windows release review](reports/workstream-c/qwen-runtime-identity-2026-12-17/windows-release-0.40.23-2026-12-18/release-review.md) matched five retained disk images to the publisher release. The owner approved the scoped publisher trust basis. The [RI1 proposal](reports/workstream-c/qwen-runtime-identity-2026-12-17/runtime-identity-0.40.23-ri1/proposal.md) describes a passive runtime identity and confinement check; it has no execution grant. Loaded process identity, local routing, runner selection and continuity remain unverified. Workstream A/C integration and fresh live grants remain open.
>
> The opt-in concurrent workflow remains separate from the sequential default. Fresh model quality, independent reviewer usefulness, exact-release CI and production qualification remain incomplete. See the [readiness matrix](docs/production/readiness.md). The checkpoints below retain earlier evidence.
>
> Historical checkpoint (3 November 2026): **owner-reviewed local analyst pilot; qualification incomplete**. The [v1.69 source-cue change](docs/production/unit-source-cues-v169-2026-11-03.md) passes 1,294 Windows tests and 1,293 Linux tests plus one skip, with clean unchanged dependencies and recovery preserving four cached exports. Its real-model effect is unverified; a [reduced consumed-r07 diagnostic](docs/production/reduced-r07-proposal-v169-2026-11-03.md) is prepared and needs a new grant.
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

## Implemented components

| Component | Implementation | External requirement / current boundary |
|---|---|---|
| LangGraph agent | Retrieval → structured analysis/brief → guardrails. | Supports local BM25 or dense retrieval over exported JSON, or Databricks Vector Search. Generation uses the configured Ollama, Groq, or OpenAI model. |
| Databricks data | `src/etl/silver_ingestion.py` validates an existing Bronze schema and refreshes Silver and Gold Delta tables. | Bronze source population, Unity Catalog grants, and compute are workspace responsibilities. |
| Vector Search | `src/indexers/vector_search_sync.py` creates or syncs a Delta Sync index using the current `databricks-ai-search` client. | Requires an existing Silver Delta table and a Databricks Vector Search endpoint. |
| Guardrails | Runtime graph calls the NeMo wrapper and fails closed on exception or rejection. | The configured rails require end-to-end adversarial and grounding validation in the target workspace; this review did not prove their semantic effectiveness. |
| Evaluation | `src/evals/run_ragas.py` computes Faithfulness, Answer Relevancy, Context Precision, and Context Recall from graph outputs. | One mock smoke case and a six-case external-filing pilot completed; no broad market-intelligence benchmark is claimed. Missing answers, contexts, or metrics abort the evaluation. |
| Tracking | Evaluation means, per-example CSV, dataset/model metadata, and elapsed time are logged to MLflow. | Local file tracking is the default unless `MLFLOW_TRACKING_URI` is configured. |
| Serving | Unity Catalog registration and endpoint scripts remain separate deployment utilities. | Endpoint deployment has not been verified. It requires a registered model version and workspace identity. |
| Automation | GitHub Actions runs unit tests on pushes to `main` and pull requests. | It intentionally does not run paid/live Databricks or model evaluations. |

## Configuration

Use Python 3.12.10 for local runs. Install the pinned direct dependencies and create a local environment file:

Create a fresh environment directory; an existing environment can retain
standalone Spark files even after installing the new application manifest.

```powershell
py -3.12 -m venv .venv-pilot-clean
.\.venv-pilot-clean\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt -c constraints-pilot.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

The `.env.example` defaults to Ollama `ami-llama3.1:8b-4k` for generation, guardrails, and judging, plus local BM25 retrieval over `data/silver_level`. This project model is defined in `config/ollama/Modelfile` and caps the context at 4096 tokens for an 8 GB RTX 4060. On the development machine, `ollama ps` reported a 5.3 GB load at 100% GPU after inference. Create the model once after installing and starting Ollama:

```powershell
ollama pull llama3.1:8b
ollama create ami-llama3.1:8b-4k -f config/ollama/Modelfile
```

The agent also limits generation to 600 tokens by default. Local 8B judges can fail structured Ragas extraction when their context or completion budget is too small; the external-filing pilot required the separate 8k judge alias and `RAGAS_MAX_TOKENS=3072`. Ragas downloads its embedding model on first run. Set `LOCAL_RETRIEVAL_CORPUS` to an exported JSON file or folder to change the local corpus, or pass `--local-corpus`. Choose BM25 or dense retrieval with `--local-retriever-mode`; dense retrieval requires a single JSON file and runs its embedding model locally. For live Databricks retrieval, use `--retriever-backend databricks` or set `RETRIEVER_BACKEND=databricks`. For hosted models, set `AGENT_LLM_PROVIDER` / `RAGAS_JUDGE_PROVIDER` and the corresponding API key. Do not use a personal API key in production.

Set Databricks access using the SDK’s supported authentication chain or workload identity. Local Python entry points load `.databricks/.databricks.env` first and `.env` second; already-exported process environment variables take precedence over both. Keep credentials out of Git. Never pass a PAT into a deployed serving endpoint; use least-privilege service principals or workload identity for deployed jobs. `.env` and `.databricks/.databricks.env` are ignored, but their historic commits still exist: rotate any credential ever committed and consider repository history cleanup before publishing.

`config/agent_config.yaml` documents reference defaults; runtime modules read environment variables and their own defaults rather than loading that file. The following names are examples to configure for your workspace:

| Setting | Default |
|---|---|
| Bronze table | `main.market_intelligence.bronze_market_feeds` |
| Silver table | `main.market_intelligence.silver_market_chunks` |
| Gold table | `main.market_intelligence.gold_market_summary` |
| Vector endpoint | `market_intelligence_vs_endpoint` |
| Vector index | `main.market_intelligence.silver_market_chunks_vector_index` |
| Index primary key / text column | `feed_id` / `clean_content` |
| Registered model | `main.market_intelligence.market_agent_model` |
| Serving endpoint | `market_agent_serving_endpoint` |

Treat these as defaults, not proof that the workspace resources exist. Use `DATABRICKS_VECTOR_SEARCH_ENDPOINT`, `DATABRICKS_VECTOR_SEARCH_INDEX`, `DATABRICKS_SOURCE_TABLE`, `DATABRICKS_GOLD_TABLE`, `DATABRICKS_MODEL_VERSION`, and `DATABRICKS_SERVING_ENDPOINT` to select provisioned resources.

## Local runs

For the current Docker Desktop browser app, use the [verified local startup instructions](docs/production/docker-desktop-startup-2026-11-01.md). The analyst server starts through `src.pilot.launch`; `main.py` runs evaluation. The host launcher checks the corpus path before Docker starts and uses an already-built local image.

The opt-in [analyst pilot](docs/pilot/workflow.md) adds a local browser workspace with bounded read-only tools, source inspection, draft corrections, human approval and revision-specific export:

```powershell
python scripts/prepare_market_sources.py
python -m src.pilot.launch
```

Start Ollama first and use the local model configuration described above. Open `http://127.0.0.1:8000`. This is a supervised local pilot; external reviewer findings are pending. See the [reviewer protocol](docs/pilot/reviewer-protocol.md) and [dependency repair record](docs/pilot/dependencies.md). Standalone PySpark is isolated in `requirements-etl.txt`; do not install it into the application environment because Databricks Connect shares its import namespace. Databricks jobs retain their workspace-provided Spark/Delta runtime.

The [analyst workflow case study](docs/pilot/case-study.md) describes the implementation,
five-case comparison, approval/recovery controls and remaining evidence gates.
The [October 26 owner-decision record](docs/pilot/owner-decisions-2026-10-26.md)
records the formatting changes and 341 passing offline tests. The subsequent
[d02 approval](docs/pilot/d02-approval-2026-10-26.md) completes owner approval and
export of all four nonempty review candidates. External usefulness and production
readiness remain unverified.

The [release contract](docs/production/release-contract.md) records owner-confirmed
load, latency and recovery targets. The [packaging guide](docs/production/packaging.md)
describes the analyst container and liveness/readiness checks. Actual local build,
Linux offline tests and recovery smoke pass; real container inference remains pending.
The [guardrail diagnostic](docs/production/guardrail-process-diagnosis.md)
distinguishes the Windows process mitigation from source-grounding policy validation.

The [evaluation protocol](docs/production/evaluation-protocol.md) records the owner-confirmed quality gates. Earlier failed attempts remain in their dated reports. The [balanced v4 package](docs/production/qualification-pool-v4-2026-10-30.md) is frozen for fresh qualification; no current twenty-case run is authorized or completed. The [v1.65 findings](docs/production/consumed-v165-findings-2026-11-02.md) and [actual r05 v1.66 follow-up](docs/production/r05-prose-v166-findings-2026-11-02.md) cover consumed development cases only. Independent reviewer tasks and feedback measurements remain pending.
The [recovery guide](docs/production/recovery.md) documents verified local SQLite
and container restoration, with scheduling/access/deployment checks still required.
Optional [principal tokens and roles](docs/production/identity.md) bind review aliases;
the default shared local bootstrap is retained. The current v1.69 offline suites pass 1,294 tests on Windows and 1,293 on Linux with one Windows-only skip. These establish engineering contracts, not model quality or multi-user production security. See the [current source-cue validation](docs/production/unit-source-cues-v169-2026-11-03.md).

Run unit tests without remote services:

```powershell
python -m pytest -q
```

The [refactor record](docs/refactoring.md) documents preserved behavior, synthetic parity fixtures, the dependency inventory, and separate migration work.

Run the corpus-aligned, single-example evaluation using the local JSON corpus, Ollama, and SQLite MLflow tracking:

```powershell
python -m main --limit 1
```

The local CLI defaults to `data/local_eval_dataset.json`, BM25 over the exported Silver JSON data, and `sqlite:///reports/mlflow.db`. The local reference is derived from `feed_113`; it is a smoke case, not a held-out benchmark. Use `--retriever-backend databricks` to explicitly exercise live Vector Search, and `--tracking-uri` to select a different MLflow store.

The older reference dataset includes facts absent from the Silver export. Evaluate it only after supplying matching source material:

```powershell
python -m main --dataset data/gold_eval_dataset.json
```

The evaluator saves `reports/eval_report_latest.csv` only after all four finite scores and an MLflow run complete. The CLI's local default overrides the Databricks tracking URI in local environment files; pass `--tracking-uri` to use another store. Avoid committing generated reports as benchmark claims; retain run IDs, dependency versions, dataset revision, and judge identity with any published result.

Use `--judge-repeats 3` to score each frozen agent response three times. The CSV retains one row per case and judge pass; MLflow logs metric means and each metric's largest within-case score range. This measures judge consistency separately from agent response variation.

For a source-backed financial-filing pilot, run `python scripts/prepare_financebench.py` and follow [the FinanceBench pilot record](docs/evaluation/financebench-filing-pilot-2026-10-15.md). The script pins source hashes and keeps downloaded benchmark data out of Git. `--frozen-inputs reports/eval_inputs_latest.json` reuses captured answers after a judge failure; a matching checkpoint resumes completed case passes. Use `--fresh-judge` when another independent judge run is intended.

For a Thailand and Southeast Asia market-intelligence slice, run `python scripts/prepare_market_sources.py` and follow [the primary-source pilot record](docs/evaluation/market-source-pilot-2026-10-16.md). Its six frozen cases have three local judge passes each. The run records source hashes, score variation, cited-page hits, and answer omissions; it is a small diagnostic sample rather than a production benchmark.

## Databricks Asset Bundle deployment

The bundle defines a single-user job cluster with a Silver/Gold ETL task followed by vector index synchronization. It expects a pre-existing Bronze table. Before authorized workspace operations, configure the intended literal host in `databricks.yml` under `targets.dev.workspace.host` and verify its authentication configuration. There is no `workspace_host` bundle variable. See the [staging configuration repair](docs/production/staging-overrides-2026-10-31.md). Choose an available node type and approved Databricks Runtime version:

```powershell
databricks bundle validate -t dev -var="node_type_id=<workspace-node-type>" -var="spark_version=<approved-runtime-version>"
databricks bundle deploy -t dev -var="node_type_id=<workspace-node-type>" -var="spark_version=<approved-runtime-version>"
databricks bundle run market_intelligence_pipeline -t dev
```

The deploy identity must have permissions to create the job/compute and read/write the configured Unity Catalog objects. Validate the actual runtime, node type, data grants, endpoint readiness, and job behavior in a non-production workspace before promoting.

## Evaluation claims

The earlier Faithfulness `0.94` and Answer Relevance `0.93` statements were unsupported and have been withdrawn. The old report contained repeated constants despite empty answers and missing retrieval context. The current evaluator does not substitute those values, does not score an empty retrieval result, and raises if any required metric is absent or invalid.

Metrics implemented are Faithfulness, Answer Relevancy, Context Precision, and Context Recall. P95 latency, cost per query, drift, and sustained performance are not measured. A single mock smoke case completed with Ollama `ami-llama3.1:8b-4k`, Ragas 0.4.3, and SQLite MLflow run `65363b39a6d54e9d83709d683853dfab`; its scores were Faithfulness 1.0000, Answer Relevancy 0.9349, Context Precision 0.9167, and Context Recall 1.0000. A three-pass judge run over its frozen response produced Faithfulness 0.5, 1.0, and 1.0. A separate six-case external-filing pilot completed with MLflow run `440bf3eeafc94d1b817d8584e3a6b347`; its 18 scores averaged Faithfulness 0.4583, Answer Relevancy 0.3253, Context Precision 0.8424, and Context Recall 0.4167. The largest within-case Answer Relevancy range was 0.3232, and only 3 of 6 questions retrieved a cited evidence page in the top five chunks. Neither run substantiates the earlier 0.94/0.93 claims. See [the smoke run](docs/evaluation/local-ragas-smoke-2026-10-15.md), [mock repeat run](docs/evaluation/local-ragas-repeat-2026-10-15.md), and [external-filing pilot](docs/evaluation/financebench-filing-pilot-2026-10-15.md) for methods and limitations.

The separate six-case BOT/IEA source pilot used a revised local Answer Relevancy prompt after the 8B judge repeatedly failed to produce the default Ragas schema. Its three-pass mean scores were Faithfulness 0.6056, Answer Relevancy 0.6306, Context Precision 1.0000, and Context Recall 0.8333 (MLflow `b5663c48e4814a19961afdc22db99087`). Faithfulness varied by up to 0.10 within one case; the other metrics were unchanged across repeats. Only 5/6 questions retrieved a cited evidence page, and several answers omitted requested facts despite the Context Precision score. The [pilot record](docs/evaluation/market-source-pilot-2026-10-16.md) explains the scoring limits. Do not combine its means with the earlier filing pilot because the judge prompts differ.

## Security and operational readiness

Before production use, complete and evidence each item in the deployment environment:

- Rotate committed credentials and remove secret blobs from Git history before making the repository public.
- Use a scoped workload identity/secret store, audit Unity Catalog grants, and ensure logs/artifacts do not contain secrets or sensitive market data.
- Verify NeMo input and output flows with prompt-injection, off-topic, PII, and grounding tests. Fail closed on unavailable policy services.
- Exercise Databricks job retries, idempotency, backfills, index lag, endpoint throttling, and recovery from partial writes.
- Configure MLflow retention/access, service health alerts, latency/cost budgets, and incident ownership.
- Run a versioned benchmark over a representative held-out dataset and publish uncertainty, provider/model versions, retrieval configuration, cost, and latency.
- Test model registration, signature compatibility, canary promotion, rollback, and endpoint authorization in the target workspace.

The repo includes extension points for future open-source components (alternative Ragas-compatible judges, embedding providers, vector backends, and tracing adapters) but does not add or deploy those components. Keep optional providers behind narrow interfaces and evaluate their operational cost before adopting them.

## Repository map

```text
config/guardrails/      NeMo rails, prompts, and custom action
config/ollama/Modelfile RTX 4060-sized local model configuration
config/agent_config.yaml Reference resource/evaluation defaults (not loaded at runtime)
data/                   Exported Medallion mock corpus and evaluation questions
src/agents/graph.py     Canonical LangGraph state and workflow
src/agents/retriever_node.py Databricks Vector Search adapter
src/etl/                Databricks Silver/Gold job
src/indexers/           Delta Sync index lifecycle
src/evals/               Ragas runner and compatibility entrypoint
src/pilot/               Local analyst UI, bounded workflow, review storage and export controls
src/models/              MLflow registration and serving utilities
tests/                   Offline unit and integration contracts
.github/workflows/ci.yml Offline pull request and main-branch checks
databricks.yml           Databricks Asset Bundle job
```

## Current validation evidence and limits

The [v1.50 diagnostic](docs/production/diagnostic-v150-findings.md) passed its mapper and r05, then failed r06 comparison coverage despite a NeMo pass. After a retained [v1.51 timeout](docs/production/diagnostic-v151-findings.md), the [lightweight transport](docs/production/mapper-transport-2026-10-29.md) retained a complete response: [correct count passages selected, false conflict returned](docs/production/diagnostic-transport-v1-findings.md). No conditional workflow ran. The [v1.52 repair](docs/production/false-conflict-repair-2026-10-29.md) rejects that unsupported state and extends literal comparison checks. Its suite passes 882 Windows / 881 Linux tests; actual model quality needs a new bounded diagnostic. The tested source-overlay image uses the previously verified dependency image, not a fresh dependency rebuild.

The owner [reviewed r05](docs/pilot/owner-review-v150-2026-10-29.md), requesting the 2023/2024 baht comparison and additional supported sectors in claim 1, approving unchanged claim 2, and waiving the two warnings for that reviewed candidate. The separate owner-provided editorial revision preserves original generation and creates no stored approval/export. Earlier r03/r04 country-edit adjudication remains separate.

The [r06-only diagnostic](docs/production/diagnostic-proposal-v151.md) was authorized and stopped at its mapper deadline; the conditional workflow did not start and the grant is closed. The prior nine-call/two-NeMo budget is closed; no twenty-case run is authorized. See the [readiness matrix](docs/production/readiness.md) and [qualification history](docs/production/qualification-continuation.md) for remaining quality, reviewer, deployment and operational gates.

## License

MIT. See [LICENSE](LICENSE).
