"""Deterministic parsers for the synthetic forms, text estimates and SVGs."""
from __future__ import annotations
import hashlib, json, re, struct, xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from .evidence import Evidence, EvidenceStore

SUPPORTED = {".json", ".txt", ".md", ".svg", ".jpg", ".jpeg", ".png", ".pdf"}
MAX_FILE_BYTES = 2_000_000
MAX_IMAGE_BYTES = 20_000_000

def classify(path: Path) -> str:
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"invalid_input: unsupported file type {path.suffix or '(none)'}")
    return {".json":"form", ".txt":"pdf", ".pdf":"pdf", ".md":"contract", ".svg":"image",
            ".jpg":"image", ".jpeg":"image", ".png":"image"}[path.suffix.lower()]
def validate_file(path: Path, root: Path) -> str:
    try:
        p = path.resolve(strict=True); p.relative_to(root.resolve(strict=True))
        limit = MAX_IMAGE_BYTES if p.suffix.lower() in {".jpg", ".jpeg", ".png"} else MAX_FILE_BYTES
        if not p.is_file() or not p.stat().st_size or p.stat().st_size > limit: raise ValueError(f"invalid_input: empty file or exceeds {limit // 1_000_000} MB")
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
def _parse_amount(raw: str) -> int | float:
    s = raw.strip().replace(" ", "").replace("\u202f", "")
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        head, _, tail = s.rpartition(",")
        s = head.replace(",", "") + "." + tail if len(tail) in (1, 2) else s.replace(",", "")
    elif "." in s:
        head, _, tail = s.rpartition(".")
        if len(tail) not in (1, 2): s = s.replace(".", "")
    v = float(s)
    return int(v) if v == int(v) else v
def _read_text(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
            return "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)
        except ImportError as exc:
            raise ValueError("extraction_failed: pypdf is not installed") from exc
        except Exception as exc:
            raise ValueError(f"extraction_failed: unreadable PDF {path.name}") from exc
    return path.read_text(encoding="utf-8")
def add_text_evidence(store: EvidenceStore, path: Path, source_type: str="pdf") -> None:
    text=_read_text(path)
    if not text.strip(): raise ValueError(f"extraction_failed: empty text document {path.name}")
    m=re.search(r"(?:total|montant)[^\d]*(\d[\d ,.]*?)\s*(?:EUR|€)",text,re.I); d=re.search(r"20\d\d-\d\d-\d\d",text)
    attrs={}
    if m: attrs["amount_eur"]=_parse_amount(m.group(1))
    if d: attrs["document_date"]=d.group(0)
    ref=f"{path.name}#text"; store.add(Evidence(_id("doc",ref),source_type,ref,"Extracted fields: "+json.dumps(attrs,ensure_ascii=False),1.0,attrs))

def add_svg_evidence(store: EvidenceStore, path: Path) -> None:
    try: root=ET.fromstring(path.read_text(encoding="utf-8"))
    except (ET.ParseError,UnicodeError) as exc: raise ValueError(f"low_quality: malformed SVG {path.name}") from exc
    texts=[" ".join(n.itertext()).strip() for n in root.iter() if n.tag.rsplit("}",1)[-1].lower() in {"title","desc","text"}]
    label=" ".join(x for x in texts if x)
    if not label: raise ValueError(f"low_quality: SVG has no readable label: {path.name}")
    ref=f"{path.name}#svg-label"; store.add(Evidence(_id("image",ref),"image",ref,f"Synthetic SVG label: {label[:250]}",1.0,{"label":label,"synthetic_vector_only":True}))

def _raster_info(path: Path) -> tuple[int, int, bool]:
    """Read dimensions and EXIF presence without loading the full image into memory."""
    with path.open("rb") as f:
        head=f.read(32)
        if path.suffix.lower()==".png":
            if len(head)<24 or head[:8]!=b"\x89PNG\r\n\x1a\n" or head[12:16]!=b"IHDR": raise ValueError(f"low_quality: corrupt PNG {path.name}")
            w,h=struct.unpack(">II",head[16:24]); return w,h,False
        if head[:2]!=b"\xff\xd8": raise ValueError(f"low_quality: corrupt JPEG {path.name}")
        f.seek(2); exif=False
        while True:
            marker_start=f.read(1)
            if not marker_start: break
            if marker_start!=b"\xff": continue
            marker=f.read(1)
            while marker==b"\xff": marker=f.read(1)
            if not marker or marker in {b"\xd8",b"\xd9"}: continue
            size_bytes=f.read(2)
            if len(size_bytes)!=2: break
            size=struct.unpack(">H",size_bytes)[0]
            if size<2: break
            if marker==b"\xe1":
                exif=f.read(min(size-2,6))==b"Exif\x00\x00"
                f.seek(size-2-(6 if exif else min(size-2,6)),1)
            elif marker[0] in {0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF}:
                body=f.read(5)
                if len(body)<5: break
                h,w=struct.unpack(">HH",body[1:5]); return w,h,exif
            else: f.seek(size-2,1)
    raise ValueError(f"low_quality: JPEG has no readable dimensions: {path.name}")

def add_raster_evidence(store: EvidenceStore, path: Path) -> None:
    w,h,has_exif=_raster_info(path)
    digest=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
    low_quality=w<128 or h<128
    ref=f"{path.name}#image"
    attrs={"width":w,"height":h,"exif_present":has_exif,"sha256":digest.hexdigest(),"quality":"low_quality" if low_quality else "dimensions_acceptable"}
    evidence=Evidence(_id("image",ref),"image",ref,f"Raster image {w}x{h}; EXIF {'present' if has_exif else 'absent'}; SHA-256 {digest.hexdigest()}.",1.0,attrs,status="uncertain" if low_quality else "validated")
    store.add(evidence)
    if low_quality: raise ValueError(f"low_quality: image dimensions {w}x{h} are below the 128x128 prototype threshold")

def add_clause_evidence(store: EvidenceStore, path: Path) -> list[dict[str,str]]:
    chunks=re.split(r"(?=^## Clause )",path.read_text(encoding="utf-8"),flags=re.M); out=[]
    for chunk in chunks:
        m=re.match(r"## Clause (C-\d+) - ([^\n]+)\n\n(.*)",chunk.strip(),re.S)
        if not m: continue
        cid,title,body=m.groups(); clause={"clause_id":cid,"title":title.strip(),"text":body.strip()}; out.append(clause)
        ref=f"{path.name}#{cid}"; store.add(Evidence(_id("clause",ref),"contract",ref,f"{cid} {title.strip()}: {body.strip()}",1.0,clause))
    return out
