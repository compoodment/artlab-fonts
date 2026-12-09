"""Build the artlab-fonts tree: one folder per family with its original files, licence and credits, and the
catalogue entries Artlab ships. Sources are pinned; every file's SHA-256 is recorded."""
import hashlib, json, shutil, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GOOGLE = "1179807583d55291a13604e30b6affd988d08bb4"     # google/fonts main, 9 Dec 2026
# usage: build.py ARTLAB_ASSETS_FONTS DEPARTURE_MONO_ZIP (Artlab's assets/fonts, Departure Mono's v1.500 release zip)
ASSETS, DEPARTURE_ZIP = map(Path, sys.argv[1:3])

FAMILIES = [
    # id, name, kinds, (google dir, files) or a local source
    ("jacquard-12", "Jacquard 12", ["display", "pixel"], ("jacquard12", ["Jacquard12-Regular.ttf"])),
    ("bungee-shade", "Bungee Shade", ["display"], ("bungeeshade", ["BungeeShade-Regular.ttf"])),
    ("syne", "Syne", ["display"], ("syne", ["Syne[wght].ttf"])),
    ("fraunces", "Fraunces", ["serif"], ("fraunces", ["Fraunces[SOFT,WONK,opsz,wght].ttf",
                                                       "Fraunces-Italic[SOFT,WONK,opsz,wght].ttf"])),
    ("unbounded", "Unbounded", ["display"], ("unbounded", ["Unbounded[wght].ttf"])),
    ("doto", "Doto", ["pixel"], ("doto", ["Doto[ROND,wght].ttf"])),
    ("climate-crisis", "Climate Crisis", ["display"], ("climatecrisis", ["ClimateCrisis[YEAR].ttf"])),
    ("bricolage-grotesque", "Bricolage Grotesque", ["display"], ("bricolagegrotesque",
                                                                 ["BricolageGrotesque[opsz,wdth,wght].ttf"])),
    ("sixtyfour", "Sixtyfour", ["display", "pixel", "mono"], ("sixtyfour", ["Sixtyfour[BLED,SCAN].ttf"])),
    ("redacted-script", "Redacted Script", ["display", "script"], ("redactedscript", ["RedactedScript-Regular.ttf",
                                                                    "RedactedScript-Light.ttf", "RedactedScript-Bold.ttf"])),
    ("kablammo", "Kablammo", ["display"], ("kablammo", ["Kablammo[MORF].ttf"])),
    ("danfo", "Danfo", ["serif", "display"], ("danfo", ["Danfo[ELSH].ttf"])),
    ("rubik-puddles", "Rubik Puddles", ["display"], ("rubikpuddles", ["RubikPuddles-Regular.ttf"])),
    ("tilt-neon", "Tilt Neon", ["display"], ("tiltneon", ["TiltNeon[XROT,YROT].ttf"])),
    ("tilt-prism", "Tilt Prism", ["display"], ("tiltprism", ["TiltPrism[XROT,YROT].ttf"])),
    ("tilt-warp", "Tilt Warp", ["display"], ("tiltwarp", ["TiltWarp[XROT,YROT].ttf"])),
    ("tac-one", "Tac One", ["display"], ("tacone", ["TacOne-Regular.ttf"])),
    ("matemasie", "Matemasie", ["display"], ("matemasie", ["Matemasie-Regular.ttf"])),
    ("ojuju", "Ojuju", ["display"], ("ojuju", ["Ojuju[wght].ttf"])),
    ("rubik-beastly", "Rubik Beastly", ["display"], ("rubikbeastly", ["RubikBeastly-Regular.ttf"])),
    ("rubik-bubbles", "Rubik Bubbles", ["display"], ("rubikbubbles", ["RubikBubbles-Regular.ttf"])),
    ("rubik-dirt", "Rubik Dirt", ["display"], ("rubikdirt", ["RubikDirt-Regular.ttf"])),
    ("rubik-distressed", "Rubik Distressed", ["display"], ("rubikdistressed", ["RubikDistressed-Regular.ttf"])),
    ("rubik-iso", "Rubik Iso", ["display"], ("rubikiso", ["RubikIso-Regular.ttf"])),
    ("rubik-lines", "Rubik Lines", ["display"], ("rubiklines", ["RubikLines-Regular.ttf"])),
    ("rubik-maze", "Rubik Maze", ["display"], ("rubikmaze", ["RubikMaze-Regular.ttf"])),
    ("rubik-microbe", "Rubik Microbe", ["display"], ("rubikmicrobe", ["RubikMicrobe-Regular.ttf"])),
    ("rubik-moonrocks", "Rubik Moonrocks", ["display"], ("rubikmoonrocks", ["RubikMoonrocks-Regular.ttf"])),
    ("rubik-pixels", "Rubik Pixels", ["display", "pixel"], ("rubikpixels", ["RubikPixels-Regular.ttf"])),
    ("rubik-scribble", "Rubik Scribble", ["display"], ("rubikscribble", ["RubikScribble-Regular.ttf"])),
    ("rubik-vinyl", "Rubik Vinyl", ["display"], ("rubikvinyl", ["RubikVinyl-Regular.ttf"])),
    ("rubik-wet-paint", "Rubik Wet Paint", ["display"], ("rubikwetpaint", ["RubikWetPaint-Regular.ttf"])),
    ("rubik-burned", "Rubik Burned", ["display"], ("rubikburned", ["RubikBurned-Regular.ttf"])),
    ("rubik-spray-paint", "Rubik Spray Paint", ["display"], ("rubikspraypaint", ["RubikSprayPaint-Regular.ttf"])),
    ("jacquard-12-charted", "Jacquard 12 Charted", ["display", "pixel"], ("jacquard12charted", ["Jacquard12Charted-Regular.ttf"])),
    ("jacquard-24", "Jacquard 24", ["display", "pixel"], ("jacquard24", ["Jacquard24-Regular.ttf"])),
    ("jacquarda-bastarda-9", "Jacquarda Bastarda 9", ["display", "pixel"], ("jacquardabastarda9", ["JacquardaBastarda9-Regular.ttf"])),
    ("jersey-10", "Jersey 10", ["display", "pixel"], ("jersey10", ["Jersey10-Regular.ttf"])),
    ("jersey-15", "Jersey 15", ["display", "pixel"], ("jersey15", ["Jersey15-Regular.ttf"])),
    ("jersey-20", "Jersey 20", ["display", "pixel"], ("jersey20", ["Jersey20-Regular.ttf"])),
    ("jersey-25", "Jersey 25", ["display", "pixel"], ("jersey25", ["Jersey25-Regular.ttf"])),
    ("workbench", "Workbench", ["mono", "display", "pixel"], ("workbench", ["Workbench[BLED,SCAN].ttf"])),
    ("handjet", "Handjet", ["display"], ("handjet", ["Handjet[ELGR,ELSH,wght].ttf"])),
    ("wavefont", "Wavefont", ["display"], ("wavefont", ["Wavefont[ROND,YELA,wght].ttf"])),
    ("recursive", "Recursive", ["display"], ("recursive", ["Recursive[CASL,CRSV,MONO,slnt,wght].ttf"])),
    ("syne-mono", "Syne Mono", ["mono", "display"], ("synemono", ["SyneMono-Regular.ttf"])),
    ("syne-tactile", "Syne Tactile", ["display"], ("synetactile", ["SyneTactile-Regular.ttf"])),
    ("bungee-inline", "Bungee Inline", ["display"], ("bungeeinline", ["BungeeInline-Regular.ttf"])),
    ("bungee-outline", "Bungee Outline", ["display"], ("bungeeoutline", ["BungeeOutline-Regular.ttf"])),
    ("bungee-hairline", "Bungee Hairline", ["display"], ("bungeehairline", ["BungeeHairline-Regular.ttf"])),
    ("tiny-5", "Tiny5", ["display", "pixel"], ("tiny5", ["Tiny5[BLED,JITT,ROND,wdth,wght].ttf", "Tiny5-Italic[BLED,JITT,ROND,wdth,wght].ttf"])),
    ("anybody", "Anybody", ["display"], ("anybody", ["Anybody[wdth,wght].ttf", "Anybody-Italic[wdth,wght].ttf"])),
    ("sixtyfour-convergence", "Sixtyfour Convergence", ["display", "pixel", "mono"], ("sixtyfourconvergence", ["SixtyfourConvergence[BLED,SCAN,XELA,YELA].ttf"])),
    ("foldit", "Foldit", ["display"], ("foldit", ["Foldit[wght].ttf"])),
    ("nabla", "Nabla", ["display"], ("nabla", ["Nabla[EDPT,EHLT].ttf"])),
    ("bungee-spice", "Bungee Spice", ["display"], ("bungeespice", ["BungeeSpice-Regular.ttf"])),
    ("bungee-tint", "Bungee Tint", ["display"], ("bungeetint", ["BungeeTint-Regular.ttf"])),
]

def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "artlab-fonts-build"})
    return urllib.request.urlopen(request, timeout=60).read()

def designer(metadata):
    for line in metadata.splitlines():
        if line.startswith("designer:"):
            return line.split(":", 1)[1].strip().strip('"')
    raise ValueError("no designer")

def style(file):
    face = file.split("[", 1)[0].removesuffix(".ttf").rsplit("-", 1)[-1]
    return face if face in {"Italic", "Light", "Bold"} else "Regular"

def pinned(path):
    data = path.read_bytes()
    return {"name": path.name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}

entries = []
for family_id, name, kinds, (folder, files) in FAMILIES:
    out = ROOT / family_id
    out.mkdir(exist_ok=True)
    base = f"https://raw.githubusercontent.com/google/fonts/{GOOGLE}/ofl/{folder}"
    for file in files:
        (out / file).write_bytes(get(f"{base}/{urllib.parse.quote(file)}"))
    (out / "OFL.txt").write_bytes(get(f"{base}/OFL.txt"))
    author = designer(get(f"{base}/METADATA.pb").decode())
    source = f"https://github.com/google/fonts/tree/{GOOGLE}/ofl/{folder}"
    (out / "CREDITS.md").write_text(f"# {name}\n\nBy {author}. SIL Open Font License 1.1 (OFL.txt).\n\n"
                                    f"Source: {source}\n")
    entries.append({"id": family_id, "name": name, "author": author, "source": source, "kinds": kinds,
                    "faces": [{"style": style(file), "file": pinned(out / file)} for file in files],
                    "licence": pinned(out / "OFL.txt")})

# Departure Mono: its own release zip, whose LICENSE is the OFL (the repository's MIT covers the website)
import zipfile
out = ROOT / "departure-mono"; out.mkdir(exist_ok=True)
with zipfile.ZipFile(DEPARTURE_ZIP) as zipped:
    (out / "DepartureMono-Regular.otf").write_bytes(zipped.read("DepartureMono-1.500/DepartureMono-Regular.otf"))
    (out / "OFL.txt").write_bytes(zipped.read("DepartureMono-1.500/LICENSE"))
source = "https://github.com/rektdeckard/departure-mono/releases/tag/v1.500"
(out / "CREDITS.md").write_text("# Departure Mono\n\nBy Helena Zhang. SIL Open Font License 1.1 (OFL.txt, from the "
                                f"font's own release; the repository's MIT licence covers its website).\n\nSource: {source}\n")
entries.append({"id": "departure-mono", "name": "Departure Mono", "author": "Helena Zhang", "source": source,
                "kinds": ["mono", "pixel"], "faces": [{"style": "Regular", "file": pinned(out / "DepartureMono-Regular.otf")}],
                "licence": pinned(out / "OFL.txt")})

# Jester: moved out of the app into this catalogue; the files and licence as Artlab shipped them
out = ROOT / "jester"; out.mkdir(exist_ok=True)
faces = []
for path in sorted(ASSETS.glob("Jester-*.ttf")):
    shutil.copyfile(path, out / path.name)
    number, card = path.stem.split("-")[1:3]
    faces.append({"style": f"{number} {card.title()}", "file": pinned(out / path.name)})
shutil.copyfile(ASSETS / "OFL-Jester.txt", out / "OFL.txt")
source = "https://jester.grifi.fr"
(out / "CREDITS.md").write_text("# Jester\n\nBy Benjamin Dumond, a fork of Velvetyne's Trickster. SIL Open Font "
                                "License 1.1 (OFL.txt): Trickster's licence carries to its derivatives.\n\n"
                                f"Source: {source}\n")
entries.append({"id": "jester", "name": "Jester", "author": "Benjamin Dumond (after Velvetyne's Trickster)",
                "source": source, "kinds": ["display"], "faces": faces, "licence": pinned(out / "OFL.txt")})

(ROOT / "catalogue-entries.json").write_text(json.dumps({"families": entries}, indent=2, ensure_ascii=False) + "\n")
print(len(entries), "families,", sum(len(e["faces"]) for e in entries), "faces,",
      round(sum(f["file"]["size"] for e in entries for f in e["faces"]) / 1e6, 2), "MB")
