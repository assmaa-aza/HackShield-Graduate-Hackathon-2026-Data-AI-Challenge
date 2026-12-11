"""Rules for clauses, consistency, fraud and blind arbitration."""
from __future__ import annotations

from datetime import date
from typing import Any


def assess(incident: dict[str, Any], policy: dict[str, Any], clauses: list[dict[str, str]],
           evidences: list[dict[str, Any]], files_ok: bool, extraction_ok: bool) -> dict[str, Any]:
    by_id = {e["evidence_id"]: e for e in evidences}
    vals = {k: [e for e in evidences if k in e.get("attributes", {})]
            for k in ("incident_date", "incident_type", "estimated_amount_eur", "amount_eur", "document_date")}
    inconsistencies = []
    fraud_indicators = []
    if incident.get("type") == "collision" and vals["estimated_amount_eur"] and vals["amount_eur"]:
        form = vals["estimated_amount_eur"][0]
        estimate = vals["amount_eur"][0]
        declared = form["attributes"]["estimated_amount_eur"]
        measured = estimate["attributes"]["amount_eur"]
        if abs(declared - measured) > max(500, declared * 0.25):
            inconsistencies.append({"type": "amount_mismatch", "values": [declared, measured],
                                    "evidence_ids": [form["evidence_id"], estimate["evidence_id"]],
                                    "severity": "high", "explanation": "Declared claim amount differs materially from repair estimate."})
            fraud_indicators.append({"indicator": "material_amount_mismatch", "weight": 0.6,
                                     "explanation": "A material amount discrepancy needs verification; it is not proof of fraud.",
                                     "evidence_ids": [form["evidence_id"], estimate["evidence_id"]], "kind": "observed_fact"})
    if incident.get("type") == "collision" and vals["incident_date"] and vals["document_date"]:
        form = vals["incident_date"][0]
        doc = vals["document_date"][0]
        try:
            delta = (date.fromisoformat(doc["attributes"]["document_date"]) -
                     date.fromisoformat(form["attributes"]["incident_date"])).days
        except (ValueError, TypeError):
            delta = 0
        if delta < 0 or delta > 30:
            expl = ("The supporting document is dated before the incident." if delta < 0
                    else "The supporting document is dated more than 30 days after the incident.")
            inconsistencies.append({"type": "date_mismatch", "values": [form["attributes"]["incident_date"], doc["attributes"]["document_date"]],
                                    "evidence_ids": [form["evidence_id"], doc["evidence_id"]], "severity": "medium",
                                    "explanation": expl})
            fraud_indicators.append({"indicator": "date_mismatch", "weight": 0.4,
                                     "explanation": expl + " It should be verified; it is not proof of fraud.",
                                     "evidence_ids": [form["evidence_id"], doc["evidence_id"]], "kind": "observed_fact"}) 

    images = [e for e in evidences if e.get("source_type") == "image" and "label" in e.get("attributes", {})]
    if incident.get("type") == "collision" and vals["estimated_amount_eur"] and images:
        form = vals["estimated_amount_eur"][0]
        if form["attributes"]["estimated_amount_eur"] > 0:
            for img in images:
                label = img["attributes"]["label"].lower()
                if any(k in label for k in ("aucun dommage", "sans dommage", "no damage", "intact")):
                    inconsistencies.append({"type": "declared_vs_visible_damage",
                        "values": [f"declared amount {form['attributes']['estimated_amount_eur']} EUR", "image label: no notable damage"],
                        "evidence_ids": [form["evidence_id"], img["evidence_id"]], "severity": "high",
                        "explanation": "A collision with a repair amount is declared, but the image shows no notable damage."})
                    fraud_indicators.append({"indicator": "declared_vs_visible_damage", "weight": 0.4,
                        "explanation": "Declared damage is not visible in the supplied image; verification needed, not proof of fraud.",
                        "evidence_ids": [form["evidence_id"], img["evidence_id"]], "kind": "observed_fact"})
                    break
    missing_repair_evidence = incident.get("type") == "collision" and not vals["amount_eur"]
    score = min(1.0, sum(i["weight"] for i in fraud_indicators))
    band = "high" if score >= 0.6 else "medium" if score >= 0.3 else "low"
    coverage = set(policy.get("coverage", []))
    incident_type = (incident.get("type") or "").lower()
    relevant = []
    for clause in clauses:
        cid = clause["clause_id"]
        if cid == "C-01" and incident_type == "collision":
            relevant.append(clause)
        if cid == "C-02" and incident_type == "mechanical_failure":
            relevant.append(clause)
        if cid in {"C-03", "C-04", "C-05"}:
            relevant.append(clause)
    refs = [c["clause_id"] for c in relevant]
    incident_date = incident.get("date")
    effective = bool(incident_date and policy.get("effective_from") <= incident_date <= policy.get("effective_to"))
    if not files_ok:
        decision, reason = "needs_human_review", "A required input is missing or invalid."
    elif not extraction_ok:
        decision, reason = "needs_human_review", "Required information could not be extracted reliably."
    elif inconsistencies:
        decision, reason = "needs_human_review", "Material cross-document inconsistencies require human verification."
    elif missing_repair_evidence:
        decision, reason = "needs_human_review", "Repair evidence is missing; clause C-03 requires human review."
    
    elif incident_type == "mechanical_failure" and "C-02" in refs and "collision_damage" not in coverage:
        decision, reason = "not_covered", "The policy's verified mechanical-failure exclusion applies."
    elif incident_type == "collision" and effective and "collision_damage" in coverage and "C-01" in refs:
        decision, reason = "covered", "The collision is within policy dates and collision damage is included."
    else:
        decision, reason = "needs_human_review", "Coverage cannot be established from the available policy clauses and evidence."
    cited = [e["evidence_id"] for e in evidences if e.get("status") == "validated"]
    return {"decision": decision, "reason": reason, "supporting_evidence_ids": cited,
            "policy_references": refs, "fraud_risk": {"score": round(score, 2), "band": band,
            "thresholds": {"medium": 0.3, "high": 0.6}, "indicators": fraud_indicators},
            "inconsistencies": inconsistencies,
            "coherence": {"status": "inconsistent" if inconsistencies else "consistent", "issues": inconsistencies},
            "review_reasons": [reason] if decision == "needs_human_review" else []}


def blind_arbiter(evidence: list[dict[str, Any]], assessment: dict[str, Any],
                  files_ok: bool = True, extraction_ok: bool = True) -> dict[str, Any]:
    """Decide using structured records only; no paths or source document access."""
    ids = {e["evidence_id"] for e in evidence if e.get("status") == "validated"}
    citations = assessment["supporting_evidence_ids"]
    verified_clauses = {e.get("attributes", {}).get("clause_id") for e in evidence
                        if e.get("source_type") == "contract" and e.get("status") == "validated"}
    if not set(citations).issubset(ids) or not set(assessment["policy_references"]).issubset(verified_clauses):
        return {"decision": "needs_human_review", "reason": "citation_invalid: unknown evidence reference",
                "supporting_evidence_ids": [], "policy_references": [], "fraud_risk": assessment["fraud_risk"],
                "review_reasons": ["citation_invalid"]}
    decision = assessment["decision"]
    reasons = list(assessment["review_reasons"])
    if not files_ok or not extraction_ok or assessment["inconsistencies"] or assessment["fraud_risk"]["band"] == "high" or assessment["decision"] == "needs_human_review":
        decision = "needs_human_review"
        if assessment["fraud_risk"]["band"] == "high":
            reasons.append("High heuristic fraud risk requires review; it does not determine coverage.")
    if decision == "not_covered" and not assessment["policy_references"]:
        decision = "needs_human_review"
        reasons.append("No verified exclusion clause supports denial.")
    if decision == "needs_human_review" and not reasons:
        reasons.append(assessment["reason"])
    return {"decision": decision, "reason": assessment["reason"], "supporting_evidence_ids": citations,
            "policy_references": assessment["policy_references"], "fraud_risk": assessment["fraud_risk"],
            "review_reasons": reasons}
