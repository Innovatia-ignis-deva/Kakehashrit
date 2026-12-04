"""Public API of the Kakehashira engine."""
import re

from .emitters import generate
from .fixer import autofix
from .parsers import parse_clike, parse_python

LANGUAGES = {"python": "Python", "cpp": "C++", "js": "JavaScript"}


def detect_language(code):
    """Best-guess language of a snippet: 'python' | 'cpp' | 'js'."""
    c = code
    score = {"python": 0, "cpp": 0, "js": 0}
    for pat, lang, wt in [
        (r"^\s*def\s+\w+\s*\(", "python", 3), (r"^\s*(elif|except)\b", "python", 3), (r"\bprint\s*\(", "python", 1),
        (r":\s*$", "python", 1), (r"^\s*import\s+\w+\s*$", "python", 2), (r"\bTrue\b|\bNone\b", "python", 2),
        (r"#include", "cpp", 5), (r"\bcout\b|\bcin\b", "cpp", 4), (r"\bint\s+main\b", "cpp", 4), (r"\bstd::", "cpp", 3),
        (r"using\s+namespace", "cpp", 4), (r"\bvector\s*<", "cpp", 3), (r"\b(int|double|bool)\s+\w+\s*[=;(]", "cpp", 2),
        (r"console\.\w+", "js", 5), (r"\bfunction\b", "js", 3), (r"\b(let|const|var)\s+\w+", "js", 3), (r"=>", "js", 2),
        (r"===", "js", 2), (r"\bdocument\.|\bprompt\(", "js", 3),
    ]:
        score[lang] += wt * len(re.findall(pat, c, re.M))
    return max(score, key=score.get) if any(score.values()) else "python"


def convert(code, src, tgt, fix_first=False):
    """Convert `code` from `src` to `tgt`.

    Returns dict(code, warnings, fixes, source_code, src). `src` may be 'auto'.
    """
    if src == "auto":
        src = detect_language(code)
    fixes = []
    if fix_first:
        code, fixes = autofix(code, src)
    if src == tgt:
        return {"code": code, "warnings": ["Source and target language are the same."], "fixes": fixes, "source_code": code, "src": src}
    nodes, warns = parse_python(code) if src == "python" else parse_clike(code, src)
    out, w2 = generate(nodes, tgt)
    plain = re.sub(r'"(?:\\.|[^"\\])*"|//.*|/\*.*?\*/', "", code, flags=re.S)
    if src in ("cpp", "js") and tgt == "python" and re.search(r"[\w)\]]\s*/\s*[\w(]", plain) and src == "cpp":
        w2.append("C++ '/' on two integers is integer division, but Python '/' always gives a float - use '//' where you need whole numbers.")
    if src == "python" and tgt == "cpp" and ("//" in plain.replace("#", "") or "/" in plain):
        w2.append("Python '/' is true division; C++ '/' on two ints truncates. Cast one operand to double where needed.")
    if tgt == "cpp" and "def " in code:
        w2.append("Functions use 'auto' parameters, so compile with -std=c++20 (or later).")
    if tgt == "js" and re.search(r"\binput\(", code) and src == "python":
        w2.append("input() became prompt(), which exists in browsers. In Node.js use the 'readline' module or 'prompt-sync'.")
    return {"code": out, "warnings": warns + w2, "fixes": fixes, "source_code": code, "src": src}
