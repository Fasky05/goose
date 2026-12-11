import ast
from pathlib import Path
import sys
import tempfile

root = Path.cwd()
sys.path.insert(0, str(root / "test"))
import run_tests

class Reporter:
    def __init__(self):
        self.failures = []
    def ok(self, what):
        print("ok ", what)
    def fail(self, what, detail):
        print("FAIL", what, detail)
        self.failures.append(what)

# Run the repository's driver tests alone. They invoke the real public CLI,
# including the regression in this commit, without waiting for all fixtures.
testfile = root / "test/run_tests.py"
tree = ast.parse(testfile.read_text(encoding="utf-8"), filename=str(testfile))
main = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "main")
driver = next(x for x in main.body if isinstance(x, ast.FunctionDef) and x.name == "driver_verbs")
report = Reporter()
with tempfile.TemporaryDirectory() as tmp:
    env = dict(vars(run_tests), exe=root / "build/goose", gendir=Path(tmp),
               r=report, cc=True, jit=True)
    exec(compile(ast.Module(body=[driver], type_ignores=[]), str(testfile), "exec"), env)
    env["driver_verbs"]()
if report.failures:
    raise SystemExit("Driver checks failed: " + ", ".join(report.failures))
