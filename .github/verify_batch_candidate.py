from pathlib import Path
import subprocess
import sys
import tempfile

root = Path.cwd()
exe = root / "build/goose"
mode = sys.argv[1]

def run(*args):
    return subprocess.run(list(map(str, args)), capture_output=True, timeout=120)

sys.path[:0] = [str(root / "test"), str(root / "scripts")]
with tempfile.TemporaryDirectory(prefix="batch-regression-") as tmp:
    target = Path(tmp)
    if mode == "result":
        fixture = root / "test/codegen/named_result_sibling_read.goose"
        want = (root / "test/expected/named_result_sibling_read.out").read_bytes()
        check = run(exe, "check", fixture)
        assert check.returncode == 0 and not check.stdout, check
        assert check.stderr.count(b"is copied on return rather than built") == 2, check.stderr
        for opt in ("-O0", "-O2"):
            jit = run(exe, "run", opt, fixture)
            assert jit.returncode == 0 and jit.stdout == want, (opt, jit)
            binary = target / ("goose-regression-" + opt[1:])
            build = run(exe, "build", opt, "--cc", "clang", "-o", binary, fixture)
            assert build.returncode == 0, (opt, build)
            native = run(binary)
            assert native.returncode == 0 and native.stdout == want, (opt, native)
            print(opt, "JIT and native: expected values for all six calls")
        print("goose check: exactly two named-result copy warnings")
    elif mode == "diagnostics":
        from diagnostics_json import check_diagnostics_json
        check_diagnostics_json(exe, target)
        print("goose check: diagnostics suite, including both option orders, passed")
    elif mode == "format":
        from format import check_cli
        check_cli(exe, target)
        print("goose format: CLI suite, including unreadable stdin and /dev/full, passed")
    else:
        raise ValueError(mode)
