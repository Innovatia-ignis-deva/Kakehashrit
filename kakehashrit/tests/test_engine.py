"""Run with:  python -m pytest -q   (or)   python tests/test_engine.py

Round-trip tests: every sample program is converted into the other languages and, when the
toolchains (g++ / node) are installed, compiled and executed. Outputs must match the original.
"""
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from engine import autofix, convert  # noqa: E402
from engine.examples import EXAMPLES  # noqa: E402

HAVE_GPP, HAVE_NODE = bool(shutil.which("g++")), bool(shutil.which("node"))


def run(lang, code, stdin=""):
    d = tempfile.mkdtemp()
    try:
        if lang == "python":
            f = os.path.join(d, "a.py"); open(f, "w").write(code)
            cmd = [sys.executable, f]
        elif lang == "js":
            f = os.path.join(d, "a.js")
            open(f, "w").write("const __lines=require('fs').readFileSync(0,'utf8').split('\\n');let __i=0;function prompt(p){process.stdout.write(p||'');return __lines[__i++]||'';}\n" + code)
            cmd = ["node", f]
        else:
            f = os.path.join(d, "a.cpp"); open(f, "w").write(code)
            c = subprocess.run(["g++", "-std=c++20", f, "-o", os.path.join(d, "a")], capture_output=True, text=True)
            if c.returncode:
                return "COMPILE ERROR: " + c.stderr[:600]
            cmd = [os.path.join(d, "a")]
        r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()
    finally:
        shutil.rmtree(d, ignore_errors=True)


def available(lang):
    return lang == "python" or (lang == "cpp" and HAVE_GPP) or (lang == "js" and HAVE_NODE)


def test_all_pairs():
    failures = []
    for name, ex in EXAMPLES.items():
        stdin = ex.get("stdin", "")
        expected = run("python", ex["python"], stdin)
        for src in ("python", "cpp", "js"):
            for tgt in ("python", "cpp", "js"):
                if src == tgt or not available(tgt):
                    continue
                res = convert(ex[src], src, tgt)
                got = run(tgt, res["code"], stdin)
                if got != expected:
                    failures.append((name, src, tgt, expected, got, res["code"]))
    for f in failures:
        print("FAIL %s %s->%s\n expected: %r\n got: %r\n--- code ---\n%s" % f)
    assert not failures, "%d conversion(s) differ" % len(failures)


def test_autofix_python():
    bad = 'def add(a, b)\n    retrun a + b;\n\nx = [1 2 3]\nif x = 5\n    prnt("hi";\n'
    fixed, fixes = autofix(bad, "python")
    compile(fixed, "<fixed>", "exec")
    assert fixes


def test_autofix_cpp():
    bad = '#include <iostream>\nint main() {\n    int x = 5\n    cout < "hi" << x << endl\n    if (x = 5) {\n        cout << "five" << endl;\n    }\n    retrun 0;\n'
    fixed, fixes = autofix(bad, "cpp")
    if HAVE_GPP:
        assert run("cpp", fixed).startswith("hi5"), fixed


def test_autofix_js():
    bad = 'consol.log("a";\nlet x = [1 2 3]\nfucntion f(a) {\n  return a * 2\n}\nconsole.log(f(3))'
    fixed, fixes = autofix(bad, "js")
    if HAVE_NODE:
        assert run("js", fixed) == "a\n6", fixed


if __name__ == "__main__":
    for t in (test_all_pairs, test_autofix_python, test_autofix_cpp, test_autofix_js):
        t()
        print("ok", t.__name__)
