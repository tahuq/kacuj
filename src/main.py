"""kacuj: symlink trace.

Reads file paths, one per line, and follows any symbolic links in them.
OK: the path exists and has no symlink in it. FIXABLE: it passes through a
symlink (or uses backslashes); --apply writes the resolved real path. WARN:
the path does not exist, or the chain is dangling or loops.

>>> import tempfile, os
>>> d = os.path.realpath(tempfile.mkdtemp())
>>> os.makedirs(d + "/real")
>>> _ = open(d + "/real/f.txt", "w").write("x")
>>> os.symlink(d + "/real", d + "/link")
>>> os.symlink(d + "/nowhere", d + "/dangling")
>>> os.symlink(d + "/loop2", d + "/loop1"); os.symlink(d + "/loop1", d + "/loop2")
>>> check(d + "/real/f.txt") == ("OK", d + "/real/f.txt")
True
>>> check(d + "/link/f.txt") == ("FIXABLE", d + "/real/f.txt")
True
>>> check(d + "/dangling")[0], check(d + "/loop1")[0], check(d + "/absent")[0]
('WARN', 'WARN', 'WARN')
>>> hops(d + "/link/f.txt")
1
>>> p = d + "/paths.txt"
>>> _ = open(p, "w").write("%s/real/f.txt\\n%s/link/f.txt\\n%s/dangling\\n" % (d, d, d))
>>> run([p])  # doctest: +ELLIPSIS
[OK] kacuj path=1 ...
[FIXABLE] kacuj path=2 ...
[WARN] kacuj path=3 ...
1
>>> run(["--first", "1", "--json", p])  # doctest: +ELLIPSIS
[{"path": 1, "status": "OK", "text": "..."}]
0
>>> run(["--apply", "--no-output", p])
1
>>> open(p + ".fixed").read().splitlines()[1] == d + "/real/f.txt"
True
>>> run([])
2
"""
import json
import os
import sys

VERSION = "0.3.6"
USAGE = "usage: kacuj [--apply] [--from-stdin] [--no-output] [--first N] [--json] FILE"
MAX_HOPS = 40


def hops(path):
    """Number of symlinks met while walking path component by component."""
    count, cur = 0, os.sep if os.path.isabs(path) else ""
    todo = [p for p in path.split("/") if p]
    while todo:
        cur = os.path.join(cur, todo.pop(0))
        if os.path.islink(cur):
            count += 1
            if count > MAX_HOPS:
                raise OSError("too many symbolic links")
            target = os.readlink(cur)
            cur = os.path.dirname(cur)
            todo = [p for p in target.split("/") if p] + todo
            if target.startswith("/"):
                cur = os.sep
    return count


def check(path):
    """Return (status, path_after_fix)."""
    path = path.replace("\\", "/")
    try:
        n = hops(path)
    except OSError:
        return "WARN", path
    if not os.path.exists(path):
        return "WARN", path
    real = os.path.realpath(path)
    return ("OK", path) if n == 0 else ("FIXABLE", real)


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    opts = dict.fromkeys(("--apply", "--from-stdin", "--no-output", "--json"), False)
    first, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a in opts:
            opts[a] = True
        elif a == "--first":
            try:
                first = int(args.pop(0))
                assert first > 0
            except (IndexError, ValueError, AssertionError):
                print("kacuj: --first needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("kacuj: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not opts["--from-stdin"] and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if opts["--from-stdin"] else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("kacuj: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    findings, fixed, failed = [], [], 0
    for n, line in enumerate(lines[:first], 1):
        status, new = check(line)
        fixed.append(new if status == "FIXABLE" else line)
        failed += status != "OK"
        findings.append({"path": n, "status": status, "text": line[:70]})
        if not opts["--json"] and not opts["--no-output"]:
            print("[%s] kacuj path=%d %s" % (status, n, line[:70]))
    if opts["--json"] and not opts["--no-output"]:
        print(json.dumps(findings))
    if opts["--apply"] and not opts["--from-stdin"]:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in fixed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
