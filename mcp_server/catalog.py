from pathlib import Path
import hashlib, json, os
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MAX_TEXT = 256 * 1024
REGISTRY = ROOT / "catalog/packages.json"

def _catalog():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))["packages"]

def _resolve(path):
    candidate = (ROOT / path).resolve()
    if not candidate.is_relative_to(ROOT) or not candidate.is_file():
        raise ValueError("Invalid catalog path")
    return candidate

def _package(package_id):
    for p in _catalog():
        if p["id"] == package_id:
            return p
    raise ValueError("Unknown package ID")

def _entry(package_id, group, item_id):
    for e in _package(package_id)[group]:
        if e["id"] == item_id:
            return e
    raise ValueError("Unknown catalog item ID")

def list_packages():
    return [{k:p[k] for k in ("id","name","version","description","status")} for p in _catalog()]

def get_package(package_id):
    p=_package(package_id)
    return {**{k:v for k,v in p.items() if k not in ("documents","artifacts")},
            "documents":[{k:d[k] for k in ("id","title")} for d in p["documents"]],
            "artifact_ids":[a["id"] for a in p["artifacts"]]}

def read_document(package_id,document_id):
    e=_entry(package_id,"documents",document_id)
    path=_resolve(e["path"])
    if path.suffix not in (".md",".txt") or path.stat().st_size>MAX_TEXT:
        raise ValueError("Unsupported document")
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=e["sha256"]:
        raise ValueError("Catalog checksum mismatch")
    return data.decode("utf-8")

def _artifact(e):
    data=dict(e)
    base=os.getenv("DOWNLOAD_BASE_URL","").rstrip("/")
    if base:
        u=urlsplit(base)
        if u.scheme != "https" or not u.netloc or u.username or u.password or u.query or u.fragment:
            raise ValueError("DOWNLOAD_BASE_URL must be an HTTPS snapshot content base")
        data["download_url"]=base+"/"+quote(e["path"],safe="/")
    return data

def list_artifacts(package_id):
    return [_artifact(e) for e in _package(package_id)["artifacts"]]

def get_artifact(package_id,artifact_id):
    return _artifact(_entry(package_id,"artifacts",artifact_id))

def validate_registry():
    ids=set()
    for p in _catalog():
        assert p["id"] not in ids
        ids.add(p["id"])
        for group in ("documents","artifacts"):
            seen=set()
            for e in p[group]:
                assert e["id"] not in seen
                seen.add(e["id"])
                data=_resolve(e["path"]).read_bytes()
                assert hashlib.sha256(data).hexdigest()==e["sha256"],e["path"]
                assert len(data)==e["bytes"],e["path"]
                assert e["path"].startswith(f"packages/{p['id']}/")
