"""Deterministic end-to-end processor for supplied synthetic claims."""
from __future__ import annotations
import json
import time
from pathlib import Path
from typing import Any
from .decision import assess, blind_arbiter
from .evidence import EvidenceError, EvidenceStore
from .extractors import add_clause_evidence, add_form_evidence, add_raster_evidence, add_svg_evidence, add_text_evidence, validate_file
def process_claim(claim: dict[str,Any], policy: dict[str,Any], dataset_root: Path, contract_path: Path, expected: dict[str,Any]|None=None) -> dict[str,Any]:
    store=EvidenceStore(claim["claim_id"]); statuses=[]; files=[]; extraction_ok=True
    add_form_evidence(store,claim,"claims.json")
    for name in claim.get("attachments",[]):
        path=(dataset_root/name).resolve()
        try:
            kind=validate_file(path,dataset_root.parent); statuses.append({"file":name,"type":kind,"status":"valid"}); files.append((path,kind))
        except (ValueError,OSError) as exc: statuses.append({"file":name,"status":"invalid_input","error":str(exc)})
    for path,kind in files:
        try:
            if kind=="image":
                if path.suffix.lower()==".svg": add_svg_evidence(store,path)
                else: add_raster_evidence(store,path)
            elif kind=="pdf": add_text_evidence(store,path)
        except (ValueError,OSError,UnicodeError) as exc:
            extraction_ok=False
            message=str(exc)
            status="low_quality" if message.startswith("low_quality:") else "extraction_failed"
            statuses.append({"file":path.name,"status":status,"error":message})
    clauses=add_clause_evidence(store,contract_path)
    files_ok=len(files)==len(claim.get("attachments",[]))
    assessment=assess(claim.get("incident",{}),policy,clauses,store.records(),files_ok,extraction_ok)
    try:
        store.validate_citations(assessment["supporting_evidence_ids"])
        result=blind_arbiter(store.records(validated_only=True),assessment,files_ok,extraction_ok)
    except EvidenceError as exc:
        result={"decision":"needs_human_review","reason":str(exc),"supporting_evidence_ids":[],"policy_references":[],"fraud_risk":assessment["fraud_risk"],"review_reasons":["citation_invalid"]}
    report={"claim_id":claim["claim_id"],"files":statuses,"evidence":store.records(),
            "coverage":{"decision":assessment["decision"],"policy_references":assessment["policy_references"]},
            "inconsistencies":assessment["inconsistencies"],"coherence":assessment["coherence"],"decision":result,
            "limitations":["Synthetic data only; SVG labels are not general image understanding.","Clauses use deterministic keyword rules; no semantic retrieval or external model."]}
    if expected: report["expected"]=expected
    return report

def process_official_dataset(repo_root: Path) -> list[dict[str,Any]]:
    root=repo_root/"data"/"synthetic-dataset"
    claims=json.loads((root/"claims.json").read_text(encoding="utf-8")); policies=json.loads((root/"policies.json").read_text(encoding="utf-8")); expected=json.loads((root/"expected-results.json").read_text(encoding="utf-8"))
    ps={p["policy_id"]:p for p in policies}; es={e["claim_id"]:e for e in expected}; contract=root/"contracts"/"auto-policy-synthetic.md"
    reports=[]
    for c in claims:
        policy=ps.get(c["policy_id"])
        if policy is None:
            reports.append({"claim_id":c["claim_id"],"files":[],"evidence":[],
                "coverage":{"decision":"needs_human_review","policy_references":[]},
                "inconsistencies":[],"coherence":{"status":"ambiguous","issues":[]},
                "decision":{"decision":"needs_human_review","reason":"invalid_input: unknown policy_id "+str(c["policy_id"]),
                    "supporting_evidence_ids":[],"policy_references":[],
                    "fraud_risk":{"score":0,"band":"low","thresholds":{"medium":0.3,"high":0.6},"indicators":[]},
                    "review_reasons":["invalid_input"]},
                "limitations":["Policy not found; no automatic decision."],"processing_ms":0})
            continue
        start=time.perf_counter()
        report=process_claim(c,policy,root,contract,es.get(c["claim_id"]))
        report["processing_ms"]=round((time.perf_counter()-start)*1000,3)
        reports.append(report)
    return reports
