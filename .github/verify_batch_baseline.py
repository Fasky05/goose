import os
from pathlib import Path
import subprocess
import sys

exe = str(Path(sys.argv[1]).resolve())
fixture = "test/codegen/named_result_sibling_read.goose"

def goose(*args, **kwargs):
    return subprocess.run([exe, *args], capture_output=True, timeout=60, **kwargs)

for opt in ("-O0", "-O2"):
    r = goose("run", opt, fixture)
    assert r.returncode == 0, (opt, r.stderr)
    assert b"[10, 20] 10" in r.stdout and b"8 [30, 40] 9 40" in r.stdout, (opt, r.stdout, r.stderr)
    print(opt, "upstream wrong values:", r.stdout.decode().splitlines()[1:4:2])
r = goose("check", fixture)
assert r.returncode == 0 and b"is copied on return" not in r.stderr, (r.returncode, r.stderr)

bad = Path("scratch_bad.goose")
bad.write_text('fn main() { let s = "bad\\q"; }')
r = goose("check", "--diagnostics", "json", "--diagnostics", "text", str(bad))
assert r.returncode == 1 and r.stdout.lstrip().startswith(b"[") and b"error" in r.stdout, r
print("upstream --diagnostics json --diagnostics text incorrectly prints JSON")

with open(os.devnull, "wb") as unreadable:
    r = subprocess.run([exe, "format", "-"], stdin=unreadable, capture_output=True, timeout=60)
assert r.returncode == 0, r
print("upstream formatter returns success with unreadable stdin")

for args, rc in ((["-"], 0), (["--check", "-"], 1)):
    with open("/dev/full", "wb") as full:
        r = subprocess.run([exe, "format", *args], input=b"fn f(){a;}\n", stdout=full,
                           stderr=subprocess.PIPE, timeout=60)
    assert r.returncode == rc, r
    print("upstream formatter fails to report unwritable stdout for", args)
