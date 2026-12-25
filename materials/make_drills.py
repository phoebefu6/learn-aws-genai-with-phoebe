"""Make each blank drill.py from its solution.py: same file, function bodies removed."""
import ast
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent / "starter"
HOW = "Fill in the functions. Run the tests as often as you like:\n    python3 -m unittest -v\nThen print the report:\n    python3 drill.py"
SOL = "One worked answer. Try drill.py first. To run the tests against this file:\n    DRILL=solution python3 -m unittest -v"
for n in range(1, 7):
    d = ROOT / f"session-{n:02d}"
    if not (d / "solution.py").exists(): continue
    src = (d / "solution.py").read_text(); assert SOL in src, n
    lines = src.splitlines()
    for f in sorted((x for x in ast.parse(src).body if isinstance(x, ast.FunctionDef)), key=lambda f: -f.lineno):
        lines[f.body[0].end_lineno:f.end_lineno] = ["    raise NotImplementedError"]
    (d / "drill.py").write_text("\n".join(lines).replace(SOL, HOW) + "\n")
