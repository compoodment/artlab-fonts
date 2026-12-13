"""Add families to this repository from pinned sources of any kind: one folder per family with its original font
files, unchanged, its licence as OFL.txt and CREDITS.md, then an entry in catalogue-entries.json.

usage: add_family.py SPEC.json      SPEC: {"families": [{"id", "name", "author", "source", "kinds", "credit",
  "licence": SOURCE, "faces": [{"style", "name", "from": SOURCE}]}]}
A SOURCE is a pinned https URL, or {"zip": URL, "member": PATH} for a file inside a release archive. Every URL must
name an exact commit or a tagged release, so the same bytes come back each time."""
import hashlib, io, json, sys, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_zips = {}


def get(url):
    if not url.startswith("https://"):
        raise ValueError(f"not an https source: {url}")
    url = url.replace("[", "%5B").replace("]", "%5D")   # variable fonts name their axes in brackets
    request = urllib.request.Request(url, headers={"User-Agent": "artlab-fonts-build"})
    return urllib.request.urlopen(request, timeout=60).read()


def fetch(source):
    if isinstance(source, str):
        return get(source)
    if source["zip"] not in _zips:
        _zips[source["zip"]] = zipfile.ZipFile(io.BytesIO(get(source["zip"])))
    return _zips[source["zip"]].read(source["member"])


def pinned(path):
    data = path.read_bytes()
    return {"name": path.name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def add(family):
    out = ROOT / family["id"]
    if out.exists():
        raise ValueError(f"{family['id']} already exists")
    out.mkdir()
    faces = []
    for face in family["faces"]:
        (out / face["name"]).write_bytes(fetch(face["from"]))
        faces.append({"style": face["style"], "file": pinned(out / face["name"])})
    (out / "OFL.txt").write_bytes(fetch(family["licence"]))
    if b"SIL Open Font License" not in (out / "OFL.txt").read_bytes():
        raise ValueError(f"{family['id']}: the licence isn't the SIL Open Font License")
    (out / "CREDITS.md").write_text(f"# {family['name']}\n\nBy {family['author']}. SIL Open Font License 1.1 "
                                    f"(OFL.txt).{(' ' + family['credit']) if family.get('credit') else ''}\n\n"
                                    f"Source: {family['source']}\n")
    return {"id": family["id"], "name": family["name"], "author": family["author"], "source": family["source"],
            "kinds": family["kinds"], "faces": faces, "licence": pinned(out / "OFL.txt")}


spec = json.loads(Path(sys.argv[1]).read_text())
catalogue = ROOT / "catalogue-entries.json"
entries = json.loads(catalogue.read_text())["families"]
known = {entry["id"] for entry in entries}
for family in spec["families"]:
    if family["id"] in known:
        raise ValueError(f"{family['id']} is already in the catalogue")
    entries.append(add(family))
    print("added", family["id"], sum(face["file"]["size"] for face in entries[-1]["faces"]), "bytes")
catalogue.write_text(json.dumps({"families": entries}, indent=2, ensure_ascii=False) + "\n")
