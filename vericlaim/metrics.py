"""Decision metrics vs expected results, and RESULTS.md generation."""
import json
import statistics
from pathlib import Path

DECISIONS = {"covered", "not_covered", "needs_human_review"}


def _expected_decision(exp):
    """Find the expected decision whatever the structure of expected-results.json."""
    if isinstance(exp, str):
        return exp if exp in DECISIONS else None
    if isinstance(exp, dict):
        for k in ("decision", "expected_decision", "expected"):
            v = _expected_decision(exp.get(k))
            if v:
                return v
        for v in exp.values():
            found = _expected_decision(v)
            if found:
                return found
    return None


def compute_metrics(reports):
    rows = []
    for r in reports:
        got = r["decision"]["decision"]
        exp = _expected_decision(r.get("expected"))
        fr = r["decision"]["fraud_risk"]
        rows.append({"claim_id": r["claim_id"], "expected": exp, "actual": got,
                     "correct": (exp == got) if exp else None,
                     "fraud_band": fr["band"], "fraud_score": fr["score"],
                     "review_reasons": r["decision"].get("review_reasons", []),
                     "processing_ms": r.get("processing_ms")})
    labeled = [x for x in rows if x["expected"]]
    labels = sorted({x["expected"] for x in labeled} | {x["actual"] for x in labeled})
    confusion = {e: {a: 0 for a in labels} for e in labels}
    for x in labeled:
        confusion[x["expected"]][x["actual"]] += 1
    times = [x["processing_ms"] for x in rows if x["processing_ms"] is not None]
    return {"n_claims": len(rows), "n_labeled": len(labeled),
            "decision_accuracy": (sum(x["correct"] for x in labeled) / len(labeled)) if labeled else None,
            "human_review_rate": sum(x["actual"] == "needs_human_review" for x in rows) / len(rows) if rows else 0,
            "avg_ms": round(statistics.mean(times), 2) if times else None,
            "max_ms": round(max(times), 2) if times else None,
            "confusion_matrix": confusion, "cases": rows}


def write_results(m, path: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    acc = "n/a" if m["decision_accuracy"] is None else f"{m['decision_accuracy']:.0%}"
    lines = ["# RESULTS — VeriClaim (cas synthétiques officiels)", "",
             "Résultats mesurés en exécutant `python -m vericlaim.cli`.", "",
             f"- Dossiers traités : {m['n_claims']} (avec décision attendue : {m['n_labeled']})",
             f"- Précision de décision : **{acc}**",
             f"- Taux de revue humaine : **{m['human_review_rate']:.0%}**",
             f"- Temps de traitement : moyenne {m['avg_ms']} ms, max {m['max_ms']} ms par dossier",
             "- Coût estimé : 0 € (règles déterministes, aucun appel API)", "",
             "## Détail par dossier", "",
             "| Claim | Attendu | Obtenu | OK | Risque fraude | ms |", "|---|---|---|---|---|---|"]
    for x in m["cases"]:
        ok = "—" if x["correct"] is None else ("oui" if x["correct"] else "non")
        lines.append(f"| {x['claim_id']} | {x['expected'] or 'n/a'} | {x['actual']} | {ok} | "
                     f"{x['fraud_band']} ({x['fraud_score']}) | {x['processing_ms']} |")
    lines += ["", "## Matrice de confusion (lignes = attendu, colonnes = obtenu)", ""]
    labels = list(m["confusion_matrix"].keys())
    if labels:
        lines += ["| attendu \\ obtenu | " + " | ".join(labels) + " |", "|---" * (len(labels) + 1) + "|"]
        for e in labels:
            lines.append(f"| {e} | " + " | ".join(str(m["confusion_matrix"][e][a]) for a in labels) + " |")
    lines += ["", "## Limites", "",
              "- Données synthétiques uniquement ; 4 dossiers officiels, donc peu de généralisation prouvée.",
              "- Pertinence des clauses par règles liées aux identifiants de clause, sans recherche sémantique.",
              "- Les images SVG synthétiques sont lues via leur libellé, pas par vision par ordinateur.",
              "- Le score de fraude est une heuristique à poids documentés, non un modèle validé.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")