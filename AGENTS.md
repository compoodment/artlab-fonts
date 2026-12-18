# Artlab fonts

Read [README.md](README.md) first. This repository provides fonts for Artlab's font browser. Artlab maintainers own the repository.

- Keep each font's original bytes, upstream licence, required notices and credits.
- Pin upstream sources to a commit or release. Record every catalogue file's size and SHA-256.
- The [MIT licence](tools/LICENSE) covers Artlab's own tooling and catalogue metadata. Each font keeps its own licence.
- Keep secrets, private paths and private conversations out of files and commit messages.

Check the catalogue with `python3 -m json.tool catalogue-entries.json >/dev/null`. Verify changed file sizes and digests before pushing.
Review the outgoing diff and run `gitleaks detect --source . --log-opts "origin/main..HEAD" --redact` with Gitleaks 8.16.
