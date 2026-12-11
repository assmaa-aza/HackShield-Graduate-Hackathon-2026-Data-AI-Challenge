"""Deterministic parsers for the synthetic forms, text estimates and SVGs."""
from __future__ import annotations
import hashlib, json, re, xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from .evidence import Evidence, EvidenceStore

SUPPORTED = {".json", ".txt", ".md", ".svg"}
MAX_FILE_BYTES = 2_000_000

def classify(path: Path) -> str:
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"invalid_input: unsupported file type {path.suffix or '(none)'}")
    return {".json":"form", ".txt":"pdf", ".md":"contract", ".svg":"image"}[path.suffix.lower()]

def validate_file(path: Path, root: Path) -> str:
    try:
        p = path.resolve(strict=True); p.relative_to(root.resolve(strict=True))
        if not p.is_file() or not p.stat().st_size or p.stat().st_size > MAX_FILE_BYTES: raise ValueError("invalid_input: empty file or exceeds 2 MB")
        p.read_bytes()
        return classify(p)
    except FileNotFoundError as exc: raise ValueError(f"invalid_input: missing file {path.name}") from exc

def _id(prefix: str, ref: str) -> str:
    slug = re.sub(r"[^a-z0-9-]+", "-", ref.lower()).strip("-")[:40]
    return f"ev-{prefix}-{slug}-{hashlib.sha1(ref.encode()).hexdigest()[:6]}"

def add_form_evidence(store: EvidenceStore, claim: dict[str, Any], source: str) -> None:
    inc = claim.get("incident") or {}
    fields = [("incident_date",inc.get("date")),("incident_type",inc.get("type")),("incident_description",inc.get("description")),("estimated_amount_eur",claim.get("estimated_amount_eur")),("policy_id",claim.get("policy_id"))]
    for key,val in fields:
        if val is None: continue
        ptr = "incident/"+key.removeprefix("incident_") if key.startswith("incident_") else key
        ref=f"{source}#/{ptr}"; store.add(Evidence(_id("form",ref),"form",ref,f"{key}={val}",1.0,{key:val}))

def add_text_evidence(store: EvidenceStore, path: Path, source_type: str="pdf") -> None:
    text=path.read_text(encoding="utf-8")
    if not text.strip(): raise ValueError(f"extraction_failed: empty text document {path.name}")
    m=re.search(r"(?:total|montant)[^\d]*(\d[\d ,.]*?)\s*(?:EUR|€)",text,re.I); d=re.search(r"20\d\d-\d\d-\d\d",text)
    attrs={}
    if m: attrs["amount_eur"]=int(re.sub(r"\D","",m.group(1)))
    if d: attrs["document_date"]=d.group(0)
    ref=f"{path.name}#text"; store.add(Evidence(_id("doc",ref),source_type,ref,"Extracted fields: "+json.dumps(attrs,ensure_ascii=False),1.0,attrs))

def add_svg_evidence(store: EvidenceStore, path: Path) -> None:
    try: root=ET.fromstring(path.read_text(encoding="utf-8"))
    except (ET.ParseError,UnicodeError) as exc: raise ValueError(f"low_quality: malformed SVG {path.name}") from exc
    texts=[" ".join(n.itertext()).strip() for n in root.iter() if n.tag.rsplit("}",1)[-1].lower() in {"title","desc","text"}]
    label=" ".join(x for x in texts if x)
    if not label: raise ValueError(f"low_quality: SVG has no readable label: {path.name}")
    ref=f"{path.name}#svg-label"; store.add(Evidence(_id("image",ref),"image",ref,f"Synthetic SVG label: {label[:250]}",1.0,{"label":label,"synthetic_vector_only":True}))

def add_clause_evidence(store: EvidenceStore, path: Path) -> list[dict[str,str]]:
    chunks=re.split(r"(?=^## Clause )",path.read_text(encoding="utf-8"),flags=re.M); out=[]
    for chunk in chunks:
        m=re.match(r"## Clause (C-\d+) - ([^\n]+)\n\n(.*)",chunk.strip(),re.S)
        if not m: continue
        cid,title,body=m.groups(); clause={"clause_id":cid,"title":title.strip(),"text":body.strip()}; out.append(clause)
        ref=f"{path.name}#{cid}"; store.add(Evidence(_id("clause",ref),"contract",ref,f"{cid} {title.strip()}: {body.strip()}",1.0,clause))
    return out
