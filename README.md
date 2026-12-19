# Artlab fonts

## What it is

Artlab’s font browser downloads families from this repository. Each folder holds the original font files,
a copy of their licence, and `CREDITS.md` naming the designers and upstream source.

Artlab’s catalogue pins each family to a commit and records the size and SHA-256 of every download.
Artlab verifies those before using the font. Projects keep the font files and licence they use so they can open offline.

## Licences

Most families use the SIL Open Font License 1.1 (`OFL.txt`). Fungal uses the Bitstream Vera licence
(`Bitstream-Vera.txt`). TeX Gyre Heros uses the GUST Font License (`GUST-Font-License.txt`); its folder also
contains the complete original GUST distribution archive. Sans Bullshit Sans uses the Apache License 2.0
(`Apache-License-2.0.txt`), Quarantype and Zara the WTFPL, version 2 (`WTFPL.txt`), and Boxis the BSD
licence (`BSD-License.txt`). See each family’s licence for
redistribution terms; the root [LICENSE](LICENSE) says the same.

Artlab's own tools in `tools/` and the catalogue metadata in `catalogue-entries.json` are under the
[MIT licence](tools/LICENSE). The font files and their upstream materials keep the terms in their family folders.

## Adding a family

To add a family, copy the original font files, the applicable licence, and credits into its own folder.
Append an entry to `catalogue-entries.json` with the family metadata and each file’s size and SHA-256.
Artlab pins the new entry to the commit that contains those files.

For OFL families from pinned sources, `tools/add_family.py tools/batches/FILE.json` does both steps: it downloads each
file and the licence from a pinned commit or tagged release (also from inside a release archive), writes the folder
with `OFL.txt` and `CREDITS.md`, refuses a licence that isn't the OFL, and appends the entries. A family under another
licence names its file and title in the batch (`"licence_file": "WTFPL.txt"`, `"licence_title"`), and further notices
the maker asks to keep (a `COPYRIGHT.md` or `TRADEMARKS.md`) go in `"notices"`.

## Questions and problems

Open an [issue](https://github.com/compoodment/artlab-fonts/issues) for a wrong file, licence or credit. Font problems
inside the app go to [Artlab's issues](https://github.com/compoodment/Artlab/issues).
