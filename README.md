# Artlab fonts

Fonts Artlab can download from its font list. Each folder is one family: its original font files, unchanged, its
licence (`OFL.txt`) and `CREDITS.md` with who made it and where it came from.

Artlab ships a catalogue that names a commit of this repository and each file's size and SHA-256. A download is
checked against those before the font can be used, and a project that uses a font keeps its own copy, licence
included, so it opens anywhere.

Every font here is under the SIL Open Font License 1.1, which allows sharing it as long as its licence travels with
it. The fonts are free to use in any artwork.

To add a family: add its folder with the original files, `OFL.txt` and `CREDITS.md`, add it to `tools/build.py`,
and run `python3 tools/build.py ARTLAB_ASSETS_FONTS DEPARTURE_MONO_ZIP` to regenerate `catalogue-entries.json`.
