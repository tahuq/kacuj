# kacuj

Lint-style symlink trace checks for file paths, implemented in Python with zero dependencies.

Symlink trace checks for file paths (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about symlink trace
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/kacuj/releases) and [wiki](https://github.com/tahuq/kacuj/wiki)

## Setup

```sh
pip install git+https://github.com/tahuq/kacuj
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python3 src/main.py sample.path
```

From code:

```python
from main import run

code = run(["--json", "sample.path"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--apply` | write fixes to a new file |
| `--from-stdin` | take input on standard input |
| `--no-output` | only the exit status matters |
| `--first N` | check only the first N paths |

## The problem

What goes wrong in practice: Unicode file names may be stored in NFC or NFD depending on the OS; and separately, symlinks can make two different paths point to one file.

## Checks

- Windows accepts both slashes but some APIs only one.
- Path length limits differ between systems and APIs.
- Case-insensitive file systems make Readme.md and README.md collide.

## Common questions

**CI friendly?**
Yes; exit status plus optional JSON.

**Large inputs?**
It reads paths incrementally, so memory use stays low.

**Does it touch the original file paths?**
Never. Fixes, if requested, go to a new file.

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.


## Reporting issues

Pull requests should add a test that fails before the fix.

## Reference

Unicode file names may be stored in NFC or NFD depending on the OS. Symlinks can make two different paths point to one file. Windows accepts both slashes but some APIs only one. Path length limits differ between systems and APIs. Case-insensitive file systems make Readme.md and README.md collide. Reserved names like CON and NUL cannot be files on Windows.

## Example run

```
[OK] kacuj path=1 Unicode file names may be stored in NFC or NFD depending on 
[OK] kacuj path=2 symlinks can make two different paths point to one file
[WARN] kacuj path=3 Windows accepts both slashes but some APIs only one
[FIXABLE] kacuj path=4 path length limits differ between systems and APIs
[WARN] kacuj path=5 case-insensitive file systems make Readme.md and README.md c
[OK] kacuj path=6 reserved names like CON and NUL cannot be files on Windows
[FIXABLE] kacuj path=7 Unicode file names may be stored in NFC or NFD depending on 
[FIXABLE] kacuj path=8 symlinks can make two different paths point to one file
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Unclear input is flagged rather than interpreted. Stable ordering of results. Results on stdout, errors on stderr.

## Releases

- 0.1.0 published as a GitHub release.
