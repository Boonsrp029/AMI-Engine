"""One authorized development attempt through A's owned process, never a batch loop.

This internal function trusts its operator to verify actual user authorization
before supplying the grant document. Default callers must not synthesize grants.
"""
import time
import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from ..schemas import ResearchRequest
from ..store import Store
from .contracts import Plan
from ._scoped_activation import prepare_composer
from .retrieval import LocalBM25Adapter
from .runner import run_stored_plan
from .qualification import _write_once

CAPACITY_EVIDENCE_FIRST = "capacity-evidence-first-v1"
POWER_EVIDENCE_FIRST = "capacity-and-directed-power-evidence-first-v1"


def _safety_excerpt(query, draft, sources, *, include_power=False):
    """Resolve one unambiguous exact span for the whole cited claim."""
    from .._evidence import build_span_catalog
    from ._request_focus import _capacity_focus, _normal, _single_power_focus, focused_text, power_claim_texts

    if len(draft["claims"]) != 1:
        return None
    claim = draft["claims"][0]
    matchers = (_capacity_focus, _single_power_focus) if include_power else (_capacity_focus,)
    matches = [(span_id, span, focus) for span_id, span in build_span_catalog(sources).items()
               for matcher in matchers for focus in matcher(query, span["text"])]
    if len(matches) != 1:
        return None
    span_id, span, focus = matches[0]
    if claim["source_ids"] != [span["source_id"]]:
        return None
    if focus["kind"] == "single_power_conversion":
        variants = power_claim_texts(focus, sources[span["source_id"]])
        matches_claim = _normal(claim["text"]) in {_normal(text) for text in variants}
    else:
        matches_claim = claim["text"] == focused_text(focus)
    if not matches_claim:
        return None
    return {"span_id": span_id, **span}


@dataclass(frozen=True)
class CaptureResponse:
    output: str
    case_id: str

    def __call__(self, record):
        if record["stage"] not in {"mapping", "composition"}:
            raise ValueError("Unknown captured model stage")
        _write_once(Path(self.output) / (self.case_id + "." + record["stage"] + ".raw.json"), record)


@dataclass(frozen=True)
class LocalSafety:
    query: str
    model: str
    output: str
    case_id: str
    model_snapshot: dict | None = None
    evidence_view: str | None = None
    judge_profile: str | None = None
    judge_contract: dict | None = None
    _judge_contract_json: str | None = field(default=None,init=False,repr=False,compare=False)

    def __post_init__(self):
        if self.evidence_view not in (None, CAPACITY_EVIDENCE_FIRST, POWER_EVIDENCE_FIRST):
            raise ValueError("Unsupported qualification safety evidence view")
        if self.judge_profile is not None or self.judge_contract is not None:
            from ._qwen_qualification import validate_contract
            object.__setattr__(self,'_judge_contract_json',validate_contract(self.judge_profile,self.judge_contract))

    def validate_case(self,case_id,output,query):
        # Bind the artifact and the exact question before clients or Store exist.
        if (self.case_id!=case_id or self.query!=query
                or Path(self.output).resolve()!=Path(output).resolve()):
            raise ValueError('Safety callback differs from admitted case, question or output')

    def validate_frozen_judge(self,contract):
        if (contract.get('judge_profile')!=self.judge_profile
                or contract.get('judge_contract')!=self.judge_contract):
            raise ValueError('Safety callback differs from frozen judge contract')
        if self.judge_profile is not None:
            from ._qwen_qualification import validate_contract
            if validate_contract(self.judge_profile,self.judge_contract)!=self._judge_contract_json:
                raise ValueError('Qualification judge contract changed after construction')
            if self.model_snapshot!=contract.get('model_snapshot'):
                raise ValueError('Safety analyst identity differs from frozen generation identity')
            pins=self.judge_contract
            for path,sha in ((pins['asset_path'],pins['asset_sha256']),
                             (pins['runtime_parity_path'],pins['runtime_parity_sha256'])):
                if contract['input_sha256'].get(path)!=sha:
                    raise ValueError('Judge asset/evidence missing from frozen inputs')

    def __call__(self, draft, sources):
        if self.judge_profile is not None:
            from ._qwen_qualification import run_qwen_safety
            return run_qwen_safety(self,draft,sources)
        from src.utils.guardrails_runner import GuardrailsRunner
        from src.pilot._model_identity import verify_model
        if self.model_snapshot is not None:
            verify_model(self.model_snapshot)
        forced = {"AGENT_LLM_PROVIDER": "ollama", "AGENT_LLM_MODEL": self.model,
                  "OLLAMA_BASE_URL": "http://localhost:11434"}
        previous = {key: os.environ.get(key) for key in forced}
        try:
            os.environ.update(forced)
            context = "\n".join(source["content"] for source in sources.values())
            excerpt = (_safety_excerpt(self.query, draft, sources,
                                       include_power=self.evidence_view == POWER_EVIDENCE_FIRST)
                       if self.evidence_view is not None else None)
            if excerpt is not None:
                context = f"Selected source excerpt:\n{excerpt['text']}\n\nComplete retrieved evidence:\n{context}"
            guard = GuardrailsRunner()
            verdicts = []
            if self.evidence_view == POWER_EVIDENCE_FIRST:
                from src.utils.guardrails_runner import strict_source_grounding

                def record_verdict(value):
                    verdicts.append(value)
                    return strict_source_grounding(value)

                guard.rails.register_output_parser(record_verdict, "strict_source_grounding")
            result = guard.validate_output(user_input=self.query,
                raw_report="\n".join(c["text"] for c in draft["claims"]),
                context=context)
            if self.evidence_view is not None:
                result = {**result, "evidence_view": self.evidence_view,
                          "leading_excerpt": excerpt,
                          "context_sha256": hashlib.sha256(context.encode("utf-8")).hexdigest()}
            if self.evidence_view == POWER_EVIDENCE_FIRST:
                result = {**result, "raw_fact_verdicts": verdicts}
            _write_once(Path(self.output) / (self.case_id + ".safety.json"), result)
            if self.model_snapshot is not None:
                verify_model(self.model_snapshot)
            return result.get("passed_guardrails") is True
        finally:
            for key, value in previous.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


def execute_development(ledger, case_id, transport, safety, verify_identity):
    started = time.monotonic()
    ledger.start(case_id)  # No client/store creation before admission.
    row = None
    error = None
    try:
        frozen = ledger.contract["cases"][case_id]
        profile=ledger.contract.get('judge_profile')
        judge_contract=ledger.contract.get('judge_contract')
        if (profile is None)!=(judge_contract is None):
            raise ValueError('Frozen judge profile and contract must be provided together')
        if isinstance(safety,LocalSafety):
            safety.validate_frozen_judge(ledger.contract)
        elif profile is not None:
            raise ValueError('Frozen judge profile requires its qualification safety callback')
        plan = Plan.model_validate_json(json.dumps(frozen["plan"]))
        if isinstance(safety,LocalSafety):
            safety.validate_case(case_id,ledger.output,plan.query)
        verify_identity(ledger.contract["model_snapshot"])
        remaining = 180 - (time.monotonic() - started)
        if remaining <= 0:
            raise TimeoutError("Preparation exhausted attempt deadline")
        # The owned runner enforces its process deadline including safety. This
        # reduction reserves preparation time within the outer 180-second bound.
        plan = plan.model_copy(update={"deadline_seconds": min(plan.deadline_seconds, remaining)})
        store = Store(ledger.output / (case_id + ".sqlite3"))
        run_id, _ = store.create(ResearchRequest(query=plan.query, request_key="qualify-" + hashlib.sha256(case_id.encode()).hexdigest()[:32]), plan.corpus_sha256)
        try:
            run_stored_plan(store, run_id, plan, frozen["corpus_path"],
                LocalBM25Adapter(frozen["corpus_path"]),
                prepare_composer(ledger.contract, frozen, plan, transport,
                    CaptureResponse(str(ledger.output), case_id)), safety)
        finally:
            row = store.get(run_id)
        verify_identity(ledger.contract["model_snapshot"])
    except Exception as exc:
        error = type(exc).__name__  # Bounded failure classification, no secret-bearing text.
    metrics = row["metrics"] if row is not None else {}
    result = {"technical_pass": error is None and row is not None and row["status"] == "needs_review",
        "main_calls": metrics.get("model_calls", 0),
        "nemo_invocations": metrics.get("guardrail_invocations", 0),
        "elapsed_seconds": time.monotonic() - started,
        "failure_type": error, "stored_run": row,
        "internal_nemo_usage": "unavailable", "monetary_cost": "unmeasured",
        "source_assessment": "pending", "owner_adjudication": "pending"}
    ledger.finish(case_id, result)  # Retain failed result before closing allowance.
    _write_once(ledger.output / (case_id + ".review.json"), {
        "status": "assistant assessment and owner adjudication pending",
        "result_file": case_id + ".result.json", "draft": row["draft"],
        "sources": row["sources"], "diagnostics": metrics.get("composition_diagnostics"),
        "note": "Review raw composer, application fallback and final claims separately; no approval/export."})
    return result
