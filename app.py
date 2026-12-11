"""VeriClaim - démo Streamlit. Lancer depuis la racine du dépôt : streamlit run app.py"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from vericlaim.pipeline import process_claim, process_official_dataset  # noqa: E402

DATA = ROOT / "data" / "synthetic-dataset"
CONTRACT = DATA / "contracts" / "auto-policy-synthetic.md"
ICON = {"covered": "✅", "not_covered": "⛔", "needs_human_review": "🟠"}
BAND = {"low": "🟢", "medium": "🟠", "high": "🔴"}

st.set_page_config(page_title="VeriClaim", page_icon="🛡️", layout="wide")


def expected_decision(exp):
    if not exp:
        return None
    for k in ("decision", "expected_decision", "expected"):
        v = exp.get(k)
        if isinstance(v, str):
            return v
        if isinstance(v, dict) and isinstance(v.get("decision"), str):
            return v["decision"]
    return None


@st.cache_data(show_spinner="Traitement des dossiers officiels...")
def load_reports():
    return process_official_dataset(ROOT)


def render_claim(r: dict) -> None:
    d = r["decision"]
    dec = d["decision"]
    msg = f"{ICON.get(dec, '')} **{dec}** — {d['reason']}"
    {"covered": st.success, "not_covered": st.error}.get(dec, st.warning)(msg)

    fr = d["fraud_risk"]
    exp = expected_decision(r.get("expected"))
    c1, c2, c3 = st.columns(3)
    c1.metric("Décision attendue", exp or "n/a")
    c2.metric("Risque de fraude (heuristique)", f"{BAND.get(fr['band'], '')} {fr['band']}")
    c3.metric("Temps de traitement", f"{r.get('processing_ms', '—')} ms")

    if d.get("review_reasons"):
        st.markdown("**Raisons de la revue humaine**")
        for x in d["review_reasons"]:
            st.markdown(f"- {x}")

    left, right = st.columns(2)
    with left:
        st.subheader("Fraude et incohérences")
        th = fr.get("thresholds", {"medium": 0.3, "high": 0.6})
        st.progress(min(float(fr["score"]), 1.0), text=f"Score {fr['score']:.2f}")
        st.caption(f"Seuils : medium ≥ {th['medium']}, high ≥ {th['high']}. "
                   "Heuristique de prototype, pas une preuve de fraude.")
        for i in fr.get("indicators", []):
            st.markdown(f"- **{i['indicator']}** (poids {i['weight']}) — {i['explanation']}  \n"
                        f"  preuves : `{', '.join(i['evidence_ids'])}`")
        if not fr.get("indicators"):
            st.markdown("Aucun indicateur de fraude.")
        st.markdown("**Incohérences entre sources**")
        for i in r.get("inconsistencies", []):
            st.warning(f"**{i['type']}** ({i['severity']}) — {i['explanation']}\n\n"
                       f"Valeurs : {i['values']}  \nPreuves : `{', '.join(i['evidence_ids'])}`")
        if not r.get("inconsistencies"):
            st.markdown("Aucune incohérence détectée.")
    with right:
        st.subheader("Clauses citées")
        refs = d.get("policy_references", [])
        clauses = [e for e in r["evidence"] if e["source_type"] == "contract"
                   and e.get("attributes", {}).get("clause_id") in refs]
        for e in clauses:
            a = e["attributes"]
            st.markdown(f"**{a['clause_id']} — {a['title']}** : {a['text']}")
        if not clauses:
            st.markdown("Aucune clause vérifiée citée.")
        st.subheader("Fichiers reçus")
        if r.get("files"):
            st.dataframe(pd.DataFrame(r["files"]), hide_index=True, use_container_width=True)
        else:
            st.markdown("Aucun fichier.")

    st.subheader("Faits extraits (traçabilité)")
    facts = [e for e in r["evidence"] if e["source_type"] != "contract"]
    if facts:
        df = pd.DataFrame(facts)[["evidence_id", "source_type", "source_ref", "claim", "confidence", "status"]]
        st.dataframe(df, hide_index=True, use_container_width=True)
    with st.expander("Limites de ce dossier"):
        for x in r.get("limitations", []):
            st.markdown(f"- {x}")
    with st.expander("Rapport JSON complet"):
        st.json(r)


# ---------------------------------------------------------------- sidebar
st.sidebar.title("🛡️ VeriClaim")
st.sidebar.caption("Traitement explicable de sinistres auto — HackShield E2")
if st.sidebar.button("Relancer le traitement"):
    st.cache_data.clear()
    st.rerun()
st.sidebar.markdown("Données **synthétiques** uniquement. Aucune donnée personnelle.")

reports = load_reports()
rows = []
for r in reports:
    d = r["decision"]
    exp = expected_decision(r.get("expected"))
    rows.append({
        "Dossier": r["claim_id"],
        "Attendu": exp or "n/a",
        "Obtenu": d["decision"],
        "Conforme": "—" if exp is None else ("✅" if exp == d["decision"] else "❌"),
        "Fraude": f"{BAND.get(d['fraud_risk']['band'], '')} {d['fraud_risk']['band']} ({d['fraud_risk']['score']:.2f})",
        "Clauses": ", ".join(d.get("policy_references", [])),
        "ms": r.get("processing_ms"),
    })
df = pd.DataFrame(rows)

st.title("VeriClaim — décision explicable sur sinistres automobile")
tab_over, tab_claim, tab_sim, tab_metrics, tab_arch = st.tabs(
    ["📊 Vue d'ensemble", "🔎 Détail d'un dossier", "🧪 Simulateur", "📈 Métriques", "🏗️ Architecture"])

with tab_over:
    labeled = df[df["Conforme"] != "—"]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Dossiers traités", len(df))
    k2.metric("Précision de décision",
              f"{(labeled['Conforme'] == '✅').mean():.0%}" if len(labeled) else "n/a")
    k3.metric("Taux de revue humaine", f"{(df['Obtenu'] == 'needs_human_review').mean():.0%}")
    k4.metric("Temps moyen", f"{df['ms'].dropna().mean():.1f} ms" if df["ms"].notna().any() else "n/a")
    st.dataframe(df, hide_index=True, use_container_width=True)
    st.caption("La fraude n'est jamais une décision automatique : un risque élevé renvoie le dossier en revue humaine.")

with tab_claim:
    choice = st.selectbox("Dossier", [r["claim_id"] for r in reports])
    render_claim(next(r for r in reports if r["claim_id"] == choice))

with tab_sim:
    st.markdown("Modifie un dossier officiel et observe comment le système réagit "
                "(pièce manquante, montant incohérent, mauvaise photo...).")
    claims = json.loads((DATA / "claims.json").read_text(encoding="utf-8"))
    policies = {p["policy_id"]: p for p in json.loads((DATA / "policies.json").read_text(encoding="utf-8"))}
    base_id = st.selectbox("Dossier de départ", [c["claim_id"] for c in claims], key="sim_base")
    base = next(c for c in claims if c["claim_id"] == base_id)
    inc = base.get("incident", {})
    all_files = sorted({a for c in claims for a in c.get("attachments", [])})
    a, b = st.columns(2)
    with a:
        types = ["collision", "mechanical_failure"]
        itype = st.selectbox("Type d'incident", types,
                             index=types.index(inc.get("type")) if inc.get("type") in types else 0,
                             key=f"type_{base_id}")
        idate = st.text_input("Date de l'incident (AAAA-MM-JJ)", inc.get("date", ""), key=f"date_{base_id}")
        desc = st.text_area("Description", inc.get("description", ""), key=f"desc_{base_id}")
    with b:
        amount = st.number_input("Montant déclaré (EUR)", min_value=0, step=50,
                                 value=int(base.get("estimated_amount_eur") or 0), key=f"amt_{base_id}")
        atts = st.multiselect("Pièces jointes", all_files, default=base.get("attachments", []),
                              key=f"att_{base_id}")
    uploads = st.file_uploader(
        "Ajouter vos propres documents (devis .txt ou .pdf, photos .jpg/.png, illustrations .svg)",
        type=["txt", "pdf", "jpg", "jpeg", "png", "svg"], accept_multiple_files=True,
        key=f"up_{base_id}")
    st.caption("Les fichiers sont analysés temporairement puis supprimés. Utilise uniquement des données "
               "synthétiques. Les photos reçoivent un contrôle qualité, EXIF et empreinte SHA-256 ; "
               "l'analyse du contenu des dégâts n'existe que pour les libellés SVG.")
    if st.button("Lancer l'analyse", type="primary"):
        c = copy.deepcopy(base)
        c["incident"] = dict(inc, type=itype, date=idate, description=desc)
        c["estimated_amount_eur"] = int(amount)
        up_dir = DATA / "_uploads"
        saved = []
        if uploads:
            up_dir.mkdir(exist_ok=True)
            for f in uploads:
                safe = Path(f.name).name
                (up_dir / safe).write_bytes(f.getvalue())
                saved.append(f"_uploads/{safe}")
        c["attachments"] = list(atts) + saved
        policy = policies.get(c["policy_id"])
        try:
            if policy is None:
                st.error("invalid_input : police inconnue, revue humaine requise.")
            else:
                render_claim(process_claim(c, policy, DATA, CONTRACT, None))
        finally:
            for s in saved:
                (DATA / s).unlink(missing_ok=True)

with tab_metrics:
    st.subheader("Matrice de confusion (lignes = attendu, colonnes = obtenu)")
    lab = df[df["Attendu"] != "n/a"]
    if len(lab):
        st.dataframe(pd.crosstab(lab["Attendu"], lab["Obtenu"]), use_container_width=True)
    else:
        st.info("Pas de décisions attendues disponibles.")
    st.subheader("Temps de traitement par dossier (ms)")
    if df["ms"].notna().any():
        st.bar_chart(df.set_index("Dossier")["ms"])
    st.subheader("Répartition des décisions")
    st.bar_chart(df["Obtenu"].value_counts())
    st.markdown("**Coût estimé :** 0 € (règles déterministes, aucun appel à une API payante).")
    st.markdown("**Limites :** 4 dossiers officiels seulement, images SVG lues via leur libellé, "
                "pertinence des clauses par règles, score de fraude heuristique non validé.")

with tab_arch:
    st.graphviz_chart("""
    digraph G {
      rankdir=LR; node [shape=box, style=rounded];
      A [label="Dossier\\n(formulaire, PDF, image)"];
      B [label="Validation\\n+ classification"];
      C [label="Orchestrateur\\ndéterministe"];
      D [label="Extracteurs\\n(formulaire, texte, image)"];
      E [label="EvidenceStore\\n(preuves tracées)"];
      F [label="Clauses du contrat"];
      G [label="Incohérences\\n+ score de fraude"];
      H [label="Arbitre aveugle"];
      I [label="Décision + rapport\\ncovered / not_covered /\\nneeds_human_review"];
      A -> B -> C -> D -> E; E -> F; E -> G; F -> H; G -> H; H -> I;
    }
    """)
    st.markdown("""
- L'**orchestrateur est du code déterministe** : aucune étape obligatoire n'est laissée à un modèle.
- L'**arbitre ne lit que des preuves structurées**, jamais les documents bruts.
- Toute citation de preuve ou de clause est **vérifiée** ; une référence inconnue donne `citation_invalid`.
- **Couverture et fraude sont séparées** : un risque élevé déclenche une revue, pas un refus.
- États d'erreur gérés : `invalid_input`, `low_quality`, `extraction_failed`, `citation_invalid`, `needs_human_review`.
""")