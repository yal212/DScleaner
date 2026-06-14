# DScleaner

A tiny macOS CLI that finds and deletes `.DS_Store` files — the Finder metadata
clutter that piles up in folders and sneaks into repos.

- Pure Python standard library, no dependencies.
- Defaults to scanning your **home directory**, or pass any path.
- Asks for confirmation before deleting; skips anything it can't remove.

## Usage

```sh
dscleaner                 # scan $HOME, confirm, delete
dscleaner ~/Projects      # scan a specific directory
dscleaner -n ~/Projects   # dry run — list matches, delete nothing
dscleaner -y ~/Projects   # skip the confirmation prompt
dscleaner -v ~/Projects   # print each file as it's deleted
dscleaner -q ~/Projects   # summary only
```

| Flag | Meaning |
| --- | --- |
| `-n`, `--dry-run` | List matches without deleting. |
| `-y`, `--yes` | Skip the confirmation prompt. |
| `-q`, `--quiet` | Print only the final summary. |
| `-v`, `--verbose` | Print each file as it is deleted. |
| `--version` | Show version. |

Exit code is `0` on success, `1` if some files were skipped (no permission) or
the run was aborted, `2` for a bad path.

## Install

### Via Homebrew (after a release is published)

```sh
# Local formula, build from source:
brew install --build-from-source ./Formula/dscleaner.rb

# Or via a tap once homebrew-dscleaner exists:
brew tap yal212/dscleaner
brew install dscleaner
```

### From source (development)

```sh
pip install -e .
python -m pytest
```

## Releasing & tap setup (maintainer notes)

1. `git init && git add -A && git commit` then push this repo to GitHub.
2. Tag and create a release, e.g. `v0.1.0`. GitHub serves a source tarball at
   `https://github.com/yal212/DScleaner/archive/refs/tags/v0.1.0.tar.gz`.
3. Compute its checksum and fill the formula:
   ```sh
   curl -L -o dscleaner.tar.gz \
     https://github.com/yal212/DScleaner/archive/refs/tags/v0.1.0.tar.gz
   shasum -a 256 dscleaner.tar.gz
   ```
   Paste the `url` + `sha256` into `Formula/dscleaner.rb`.
4. Create a separate tap repo named `homebrew-dscleaner`, drop the formula into
   its `Formula/` directory, and push. Users can then
   `brew install yal212/dscleaner/dscleaner`.

## License

MIT — see [LICENSE](LICENSE).
