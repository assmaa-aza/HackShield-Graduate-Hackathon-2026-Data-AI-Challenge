"""Write JSON and Markdown claim reports."""
import json
from pathlib import Path
from typing import Any

def write_reports(reports: list[dict[str,Any]], out: Path) -> None:
    out.mkdir(parents=True,exist_ok=True)
    (out/"claims.json").write_text(json.dumps(reports,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    lines=["# VeriClaim — rapports synthétiques","","Faits extraits et inférences du système sont présentés séparément.",""]
    for r in reports:
        d=r["decision"]; lines += [f"## {r['claim_id']}","",f"**Décision :** `{d['decision']}` — {d['reason']}",f"**Risque (heuristique) :** {d['fraud_risk']['band']} ({d['fraud_risk']['score']:.2f})",f"**Clauses :** {', '.join(d['policy_references']) or 'aucune'}","","### Faits extraits",""]
        lines += [f"- `{e['evidence_id']}` ({e['source_ref']}) : {e['claim']}" for e in r["evidence"]]
        lines += ["","### Incohérences",""] + ([f"- {i['explanation']} (preuves : {', '.join(i['evidence_ids'])})" for i in r["inconsistencies"]] or ["- Aucune détectée."])
        lines += ["","### Limites","",*[f"- {x}" for x in r["limitations"]],""]
    (out/"claims.md").write_text("\n".join(lines),encoding="utf-8")
