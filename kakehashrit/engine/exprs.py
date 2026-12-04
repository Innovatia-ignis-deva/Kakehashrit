"""Expression translation.

Python-style syntax is used as the neutral form:  source -> neutral -> target.
"""
import re

__all__ = ["protect_strings", "split_top", "strip_outer_parens", "to_py_expr", "from_py_expr", "top_find"]


# --------------------------------------------------------------------------- strings
def protect_strings(s):
    """Replace every string literal by a placeholder __S<n>__. Returns (text, store)."""
    out, store, i, n = [], [], 0, len(s)
    while i < n:
        c = s[i]
        prefix = ""
        if c in "fF" and i + 1 < n and s[i + 1] in "\"'" and (i == 0 or not (s[i - 1].isalnum() or s[i - 1] == "_")):
            prefix, j = "f", i + 1
            q = s[j]
        elif c in "\"'`":
            q, j = c, i
        else:
            out.append(c)
            i += 1
            continue
        k = j + 1
        while k < n and s[k] != q:
            if s[k] == "\\":
                k += 1
            k += 1
        store.append((prefix, q, s[j:k + 1]))
        out.append("__S%d__" % (len(store) - 1))
        i = k + 1
    return "".join(out), store


def restore_strings(s, store, conv):
    return re.sub(r"__S(\d+)__", lambda m: conv(*store[int(m.group(1))]), s)


def split_top(s, sep=","):
    """Split on `sep` at bracket depth 0, outside string literals."""
    parts, cur, depth, i, n, L = [], [], 0, 0, len(s), len(sep)
    while i < n:
        c = s[i]
        if c in "\"'`":
            j = i + 1
            while j < n and s[j] != c:
                if s[j] == "\\":
                    j += 1
                j += 1
            cur.append(s[i:j + 1])
            i = j + 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if depth == 0 and s.startswith(sep, i):
            parts.append("".join(cur))
            cur = []
            i += L
            continue
        cur.append(c)
        i += 1
    parts.append("".join(cur))
    return [p.strip() for p in parts]


def strip_outer_parens(s):
    s = s.strip()
    while s.startswith("(") and s.endswith(")"):
        depth = 0
        for i, c in enumerate(s):
            depth += c == "("
            depth -= c == ")"
            if depth == 0 and i < len(s) - 1:
                return s
        s = s[1:-1].strip()
    return s


def top_find(s, token, start=0):
    """Index of `token` at bracket depth 0 (s must already have strings protected)."""
    depth = 0
    for i in range(start, len(s)):
        c = s[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif depth == 0 and s.startswith(token, i):
            return i
    return -1


# --------------------------------------------------------------------------- f-string / template helpers
def _parse_fstring(inner):
    """'a {x} b {{c}}' -> [('t','a '),('e','x'),('t',' b {c}')]"""
    parts, buf, i, n = [], [], 0, len(inner)
    while i < n:
        if inner.startswith("{{", i):
            buf.append("{"); i += 2
        elif inner.startswith("}}", i):
            buf.append("}"); i += 2
        elif inner[i] == "{":
            depth, j = 1, i + 1
            while j < n and depth:
                depth += inner[j] == "{"
                depth -= inner[j] == "}"
                j += 1
            if buf:
                parts.append(("t", "".join(buf))); buf = []
            parts.append(("e", inner[i + 1:j - 1]))
            i = j
        else:
            buf.append(inner[i]); i += 1
    if buf:
        parts.append(("t", "".join(buf)))
    return parts


def _dq(text):
    """Escape for a double-quoted literal."""
    out, i = [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            out.append(text[i:i + 2]); i += 2
            continue
        out.append('\\"' if text[i] == '"' else text[i]); i += 1
    return "".join(out)


# --------------------------------------------------------------------------- source -> neutral
_MATH_FN = "sqrt|floor|ceil|sin|cos|tan|exp|log|pow"
INT_VARS = set()   # names declared as integers in the C++ source being parsed (so '/' can become '//')


def to_py_expr(e, src):
    e = e.strip()
    if not e:
        return e
    s, store = protect_strings(e)
    s = s.replace("std::", "")
    if src == "cpp":
        ints = "|".join(sorted(INT_VARS, key=len, reverse=True) + [r"\d+"]) if INT_VARS else r"\d+"
        s = re.sub(r"(?<![\w.])(%s)\s*/\s*(%s)(?![\w.])" % (ints, ints), r"\1 // \2", s)
    s = s.replace("===", "==").replace("!==", "!=")
    s = s.replace("&&", " and ").replace("||", " or ")
    s = re.sub(r"!(?!=)", " not ", s)
    s = re.sub(r"\btrue\b", "True", s)
    s = re.sub(r"\bfalse\b", "False", s)
    s = re.sub(r"\b(?:null|nullptr|NULL|undefined)\b", "None", s)
    # casts
    s = re.sub(r"static_cast<\s*(int|long)\s*>\s*\(", "int(", s)
    s = re.sub(r"static_cast<\s*(double|float)\s*>\s*\(", "float(", s)
    s = re.sub(r"\(\s*(int|long)\s*\)\s*(\w+)\b(?!\()", r"int(\2)", s)
    s = re.sub(r"\(\s*(double|float)\s*\)\s*(\w+)\b(?!\()", r"float(\2)", s)
    # members
    s = re.sub(r"([\w.\]]+)\.(?:size|length)\(\)", r"len(\1)", s)
    s = re.sub(r"([\w.\]]+)\.length\b(?!\()", r"len(\1)", s)
    s = re.sub(r"\.(?:push_back|push)\(", ".append(", s)
    s = re.sub(r"\b(?:toUpperCase)\(\)", "upper()", s)
    s = re.sub(r"\b(?:toLowerCase)\(\)", "lower()", s)
    s = re.sub(r"\.includes\(", ".__contains__(", s)  # reversed below
    # conversions
    s = re.sub(r"(?<![\w.])(?:to_string|String)\(", "str(", s)
    s = re.sub(r"(?<![\w.])(?:parseInt|stoi)\(", "int(", s)
    s = re.sub(r"(?<![\w.])(?:parseFloat|stof|stod|Number)\(", "float(", s)
    s = re.sub(r"(?<![\w.])prompt\(", "input(", s)
    s = re.sub(r"(?<![\w.])string\(", "str(", s)
    # math
    s = re.sub(r"(?<![\w.])(?:Math\.)?pow\(([^(),]+),\s*([^(),]+)\)", r"(\1 ** \2)", s)
    s = re.sub(r"\bMath\.PI\b|\bM_PI\b", "math.pi", s)
    s = re.sub(r"\bMath\.(abs|min|max)\(", r"\1(", s)
    s = re.sub(r"\bMath\.(\w+)\(", r"math.\1(", s)
    s = re.sub(r"(?<![\w.])fabs\(", "abs(", s)
    s = re.sub(r"(?<![\w.])(%s)\(" % _MATH_FN, r"math.\1(", s)
    # initializer list {1,2} -> [1, 2]
    st = s.strip()
    if st.startswith("{") and st.endswith("}") and ":" not in st:
        s = "[" + st[1:-1] + "]"
    # membership
    s = re.sub(r"find\((\w+)\.begin\(\),\s*\1\.end\(\),\s*([^()]+?)\)\s*!=\s*\1\.end\(\)", r"(\2 in \1)", s)
    s = re.sub(r"find\((\w+)\.begin\(\),\s*\1\.end\(\),\s*([^()]+?)\)\s*==\s*\1\.end\(\)", r"(\2 not in \1)", s)
    s = re.sub(r"\bnot\s+([\w.]+)\.__contains__\(([^()]*)\)", r"(\2 not in \1)", s)
    s = re.sub(r"([\w.]+)\.__contains__\(([^()]*)\)", r"(\2 in \1)", s)

    # ternary  c ? a : b   (innermost parenthesised groups first, then the whole expression)
    def _tern(t):
        q = top_find(t, "?")
        c = top_find(t, ":", q) if q != -1 else -1
        if q == -1 or c == -1:
            return t
        return "%s if %s else %s" % (t[q + 1:c].strip(), t[:q].strip(), t[c + 1:].strip())
    while True:
        m = re.search(r"\(([^()]*\?[^()]*:[^()]*)\)", s)
        if not m:
            break
        s = s[:m.start()] + "(" + _tern(m.group(1)) + ")" + s[m.end():]
    s = _tern(s)
    s = re.sub(r"\s+", " ", s).strip()

    def conv(prefix, q, lit):
        if q == "`":
            inner = lit[1:-1]
            if "${" in inner:
                pieces = re.split(r"\$\{(.*?)\}", inner)
                body = ""
                for k, p in enumerate(pieces):
                    body += "{%s}" % to_py_expr(p, src) if k % 2 else p.replace("{", "{{").replace("}", "}}")
                return 'f"%s"' % _dq(body)
            return '"%s"' % _dq(inner)
        return lit
    return restore_strings(s, store, conv)


# --------------------------------------------------------------------------- neutral -> target
_SIMPLE = r"[\w.]+(?:\([^()]*\))?"


def from_py_expr(e, tgt, strvars=()):
    e = e.strip()
    if not e or tgt == "python":
        return e
    s, store = protect_strings(e)
    cpp = tgt == "cpp"
    # membership
    s = re.sub(r"(%s)\s+not\s+in\s+(%s)" % (_SIMPLE, _SIMPLE),
               (lambda m: "find(%s.begin(), %s.end(), %s) == %s.end()" % (m[2], m[2], m[1], m[2])) if cpp
               else (lambda m: "!%s.includes(%s)" % (m[2], m[1])), s)
    s = re.sub(r"(%s)\s+in\s+(%s)" % (_SIMPLE, _SIMPLE),
               (lambda m: "find(%s.begin(), %s.end(), %s) != %s.end()" % (m[2], m[2], m[1], m[2])) if cpp
               else (lambda m: "%s.includes(%s)" % (m[2], m[1])), s)
    s = re.sub(r"\band\b", "&&", s)
    s = re.sub(r"\bor\b", "||", s)
    s = re.sub(r"\bnot\s+", "!", s)
    s = re.sub(r"\bTrue\b", "true", s)
    s = re.sub(r"\bFalse\b", "false", s)
    s = re.sub(r"\bNone\b", "nullptr" if cpp else "null", s)
    # arithmetic
    s = re.sub(r"(%s)\s*//\s*(%s)" % (_SIMPLE, _SIMPLE),
               (lambda m: "(%s / %s)" % (m[1], m[2])) if cpp else (lambda m: "Math.floor(%s / %s)" % (m[1], m[2])), s)
    if cpp:
        s = re.sub(r"(%s)\s*\*\*\s*(%s)" % (_SIMPLE, _SIMPLE), r"pow(\1, \2)", s)
    # builtins / methods
    arg = r"((?:[^()]|\([^()]*\))*)"
    s = re.sub(r"\blen\(%s\)" % arg, (r"\1.size()" if cpp else r"\1.length"), s)
    s = re.sub(r"\.append\(", ".push_back(" if cpp else ".push(", s)
    s = re.sub(r"(?<![\w.])str\(", "to_string(" if cpp else "String(", s)
    if cpp:
        s = re.sub(r"(?<![\w.])float\(", "double(", s)
    else:
        s = re.sub(r"(?<![\w.])int\(", "parseInt(", s)
        s = re.sub(r"(?<![\w.])float\(", "parseFloat(", s)
        s = re.sub(r"\.upper\(\)", ".toUpperCase()", s)
        s = re.sub(r"\.lower\(\)", ".toLowerCase()", s)
        s = re.sub(r"\.strip\(\)", ".trim()", s)
    # math
    s = re.sub(r"\bmath\.pi\b", "M_PI" if cpp else "Math.PI", s)
    s = re.sub(r"\bmath\.(\w+)\(", (r"\1(" if cpp else r"Math.\1("), s)
    if not cpp:
        s = re.sub(r"(?<![\w.])(abs|min|max)\(", r"Math.\1(", s)
    # ternary  a if c else b
    i = top_find(s, " if ")
    if i != -1:
        j = top_find(s, " else ", i)
        if j != -1:
            a, c, b = s[:i], s[i + 4:j], s[j + 6:]
            s = "(%s ? %s : %s)" % (c.strip(), a.strip(), b.strip())
    s = re.sub(r"\s+", " ", s).strip()

    def conv(prefix, q, lit):
        inner = lit[1:-1]
        if prefix == "f":
            parts = _parse_fstring(inner)
            if cpp:
                out = []
                for kind, v in parts:
                    if kind == "t":
                        out.append('"%s"' % _dq(v))
                    else:
                        ex = v.split("!")[0].strip()
                        tx = from_py_expr(ex, tgt, strvars)
                        out.append(("string(%s)" % tx) if ex in strvars else "to_string(%s)" % tx)
                if not out:
                    return '""'
                joined = " + ".join(out)
                if not out[0].startswith('"') and len(out) > 1 and not out[1].startswith('"') and not out[0].startswith("string("):
                    joined = "string(%s) + %s" % (out[0], " + ".join(out[1:]))
                return "(%s)" % joined if len(out) > 1 else out[0]
            body = ""
            for kind, v in parts:
                if kind == "t":
                    body += v.replace("`", "\\`").replace("${", "\\${")
                else:
                    m = re.match(r"^(.*?):\.(\d+)f$", v)
                    body += "${%s}" % (("(%s).toFixed(%s)" % (from_py_expr(m[1], tgt, strvars), m[2])) if m else from_py_expr(v.split("!")[0], tgt, strvars))
            return "`%s`" % body
        if q == "'" and cpp:
            return '"%s"' % _dq(inner.replace("\\'", "'"))
        return lit
    return restore_strings(s, store, conv)
