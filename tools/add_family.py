"""Add families to this repository from pinned sources of any kind: one folder per family with its original font
files, unchanged, its licence as OFL.txt and CREDITS.md, then an entry in catalogue-entries.json.

usage: add_family.py SPEC.json      SPEC: {"families": [{"id", "name", "author", "source", "kinds", "credit",
  "licence": SOURCE, "notices": [{"name", "from": SOURCE}], "faces": [{"style", "name", "from": SOURCE}]}]}
  "notices" is optional: further files the maker asks to keep with the font, kept in the family's folder.
  A licence other than the OFL names its file and title: "licence_file": "WTFPL.txt", "licence_title": "...".
A SOURCE is a pinned https URL, or {"zip": URL, "member": PATH} for a file inside a release archive. Every URL must
name an exact commit or a tagged release, so the same bytes come back each time. A host that can't be pinned (a maker's
own site) is accepted only with the bytes' SHA-256: {"url": URL, "sha256": HEX}, or "sha256" beside "zip", checked
before anything is written."""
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


def checked(data, sha256, url):
    if sha256 and hashlib.sha256(data).hexdigest() != sha256.lower():
        raise ValueError(f"{url}: SHA-256 doesn't match the one given")
    return data


def fetch(source):
    if isinstance(source, str):
        return get(source)
    if "url" in source:
        return checked(get(source["url"]), source["sha256"], source["url"])
    if source["zip"] not in _zips:
        _zips[source["zip"]] = zipfile.ZipFile(io.BytesIO(checked(get(source["zip"]), source.get("sha256"), source["zip"])))
    return _zips[source["zip"]].read(source["member"])


def is_ofl(data):
    """The licence names the SIL OFL, in any case and in UTF-8 or UTF-16 (Gnomon's is in capitals, Bluu Next's is
    UTF-16)."""
    text = data.decode("utf-16") if data[:2] in (b"\xff\xfe", b"\xfe\xff") else data.decode("utf-8", "replace")
    return "sil open font license" in text.lower()


def artlab_name(name):
    """Artlab downloads a file by its name in a URL, so names keep to letters, digits and - _ . [ ] , (Monaspace's
    "Monaspace Radon Var.ttf" became Monaspace-Radon-Var.ttf)."""
    if not (0 < len(name) <= 120 and all(c.isascii() and (c.isalnum() or c in "-_.[],") for c in name)):
        raise ValueError(f"{name!r}: rename it with letters, digits and - _ . [ ] , only (keep the bytes)")
    return name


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
        (out / artlab_name(face["name"])).write_bytes(fetch(face["from"]))
        faces.append({"style": face["style"], "file": pinned(out / face["name"])})
    licence = out / family.get("licence_file", "OFL.txt")
    licence.write_bytes(fetch(family["licence"]))
    for notice in family.get("notices", []):              # a maker's COPYRIGHT.md or TRADEMARKS.md beside the licence
        (out / notice["name"]).write_bytes(fetch(notice["from"]))
    title = family.get("licence_title", "SIL Open Font License 1.1")
    if licence.name == "OFL.txt" and not is_ofl(licence.read_bytes()):
        raise ValueError(f"{family['id']}: the licence isn't the SIL Open Font License")
    (out / "CREDITS.md").write_text(f"# {family['name']}\n\nBy {family['author']}. {title} "
                                    f"({licence.name}).{(' ' + family['credit']) if family.get('credit') else ''}\n\n"
                                    f"Source: {family['source']}\n")
    return {"id": family["id"], "name": family["name"], "author": family["author"], "source": family["source"],
            "kinds": family["kinds"], "faces": faces, "licence": pinned(licence)}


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
