"""Parsers: source code -> language-neutral IR (list of dict nodes)."""
import ast
import re

from . import exprs
from .exprs import protect_strings, split_top, strip_outer_parens, to_py_expr

INPUT_RE = re.compile(r"^(?:(int|float|str)\(\s*)?input\((.*?)\)\s*\)?$", re.S)
CTRL = {"if", "else", "while", "for", "switch", "return", "do", "catch", "try", "case"}


def neutral_type(t):
    t = (t or "").replace("std::", "")
    t = re.sub(r"\b(const|unsigned|signed|static)\b", "", t)
    t = re.sub(r"[&*]", "", t).strip()
    t = re.sub(r"\s+", " ", t)
    if t in ("int", "long", "short", "long long", "size_t", "int64_t", "uint64_t", "int32_t"):
        return "int"
    if t in ("double", "float"):
        return "float"
    if t in ("string", "char"):
        return "str"
    if t == "bool":
        return "bool"
    if t.startswith(("vector", "array")):
        return "list"
    if t == "void":
        return "void"
    return None


def make_assign(target, val, vtype=None):
    """Build an assign node, recognising input()/prompt()."""
    m = INPUT_RE.match(val.strip())
    if m and re.fullmatch(r"[A-Za-z_]\w*", target):
        return {"t": "input", "name": target, "prompt": m.group(2).strip(), "cast": m.group(1) or vtype}
    return {"t": "assign", "target": target, "expr": val, "vtype": vtype}


def _literal_str(s, default):
    try:
        v = ast.literal_eval(s.strip())
        return v if isinstance(v, str) else default
    except Exception:
        return default


# =========================================================================== PYTHON
def _py_split_comment(line):
    prot, store = protect_strings(line)
    i = prot.find("#")
    if i == -1:
        return line.rstrip(), None
    # map back: rebuild code part by restoring placeholders
    code = re.sub(r"__S(\d+)__", lambda m: store[int(m.group(1))][2] if not store[int(m.group(1))][0] else "f" + store[int(m.group(1))][2], prot[:i])
    return code.rstrip(), prot[i + 1:].strip()


def _py_logical_lines(src):
    items, buf, buf_indent, depth = [], "", 0, 0
    for raw in src.replace("\t", "    ").splitlines():
        if not raw.strip():
            continue
        if not buf and raw.strip().startswith("#"):
            items.append((len(raw) - len(raw.lstrip()), raw.strip()[1:].strip(), "comment"))
            continue
        code, comment = _py_split_comment(raw)
        if not buf:
            buf_indent = len(raw) - len(raw.lstrip())
        buf += (" " if buf else "") + code.strip()
        prot, _ = protect_strings(buf)
        depth = sum(prot.count(c) for c in "([{") - sum(prot.count(c) for c in ")]}")
        if depth > 0 or buf.endswith("\\"):
            buf = buf.rstrip("\\")
            continue
        if buf:
            items.append((buf_indent, buf, "code"))
        if comment:
            items.append((buf_indent, comment, "comment"))
        buf = ""
    if buf:
        items.append((buf_indent, buf, "code"))
    return items


def _split_header(text):
    prot, _ = protect_strings(text)
    depth = 0
    for i, c in enumerate(prot):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == ":" and depth == 0:
            # map index in protected text to original: protected only shrinks strings, so re-find
            head_prot, rest_prot = prot[:i], prot[i + 1:]
            return _unprotect_slice(text, head_prot, rest_prot)
    return text, ""


def _unprotect_slice(text, head_prot, rest_prot):
    _, store = protect_strings(text)
    f = lambda p: re.sub(r"__S(\d+)__", lambda m: ("f" if store[int(m.group(1))][0] else "") + store[int(m.group(1))][2], p)
    return f(head_prot).strip(), f(rest_prot).strip()


def _parse_params(raw):
    params = []
    for p in split_top(raw, ","):
        if not p:
            continue
        m = re.match(r"^\*{0,2}(\w+)\s*(?::\s*([^=]+?))?\s*(?:=\s*(.+))?$", p)
        if not m:
            continue
        hint = (m.group(2) or "").strip()
        hint = {"int": "int", "float": "float", "str": "str", "bool": "bool"}.get(hint, "list" if hint.startswith(("list", "List")) else None)
        params.append({"name": m.group(1), "type": hint, "default": m.group(3)})
    return params


def parse_python(src):
    warnings = []
    items = _py_logical_lines(src)
    if not items:
        return [], warnings
    first = next((it for it in items if it[2] == "code"), items[0])
    nodes, _ = _py_block(items, 0, first[0], warnings)
    return nodes, warnings


def _py_body(items, pos, ind, inline, w):
    if inline:
        return _py_simple(inline, w), pos
    nxt = next((k for k in range(pos, len(items)) if items[k][2] == "code"), None)
    if nxt is not None and items[nxt][0] > ind:
        return _py_block(items, pos, items[nxt][0], w)
    return [], pos


def _py_if(items, pos, w):
    ind, text, _ = items[pos]
    head, inline = _split_header(text)
    cond = re.sub(r"^(?:el)?if\b", "", head).strip()
    body, pos = _py_body(items, pos + 1, ind, inline, w)
    node = {"t": "if", "cond": strip_outer_parens(cond), "body": body, "orelse": []}
    if pos < len(items) and items[pos][2] == "code" and items[pos][0] == ind:
        nt = items[pos][1]
        if re.match(r"elif\b", nt):
            sub, pos = _py_if(items, pos, w)
            sub["_elif"] = True
            node["orelse"] = [sub]
        elif re.match(r"else\s*:", nt):
            _, inl = _split_header(nt)
            node["orelse"], pos = _py_body(items, pos + 1, ind, inl, w)
    return node, pos


def _py_block(items, pos, indent, w):
    nodes = []
    while pos < len(items):
        ind, text, kind = items[pos]
        if kind == "comment":
            nodes.append({"t": "comment", "text": text})
            pos += 1
            continue
        if ind < indent:
            break
        if re.match(r"if\b", text):
            if re.match(r"if\s+__name__\s*==", text):
                body, pos = _py_body(items, pos + 1, ind, "", w)
                nodes.extend(body)
                continue
            node, pos = _py_if(items, pos, w)
            nodes.append(node)
            continue
        if re.match(r"(elif|else)\b", text):
            w.append("Stray '%s' without matching 'if' was skipped." % text.split()[0])
            pos += 1
            continue
        head, inline = _split_header(text)
        m = re.match(r"while\b(.*)$", head)
        if m:
            body, pos = _py_body(items, pos + 1, ind, inline, w)
            nodes.append({"t": "while", "cond": strip_outer_parens(m.group(1)), "body": body})
            continue
        m = re.match(r"for\s+(.+?)\s+in\s+(.+)$", head)
        if m and text.startswith("for"):
            body, pos = _py_body(items, pos + 1, ind, inline, w)
            var, it = m.group(1).strip("() "), m.group(2).strip()
            r = re.fullmatch(r"range\((.*)\)", it)
            if r:
                a = split_top(r.group(1))
                start, stop, step = ("0", a[0], "1") if len(a) == 1 else (a[0], a[1], "1") if len(a) == 2 else (a[0], a[1], a[2])
                nodes.append({"t": "for_range", "var": var, "start": start, "stop": stop, "step": step, "body": body})
            else:
                if re.match(r"(enumerate|zip)\(|\.items\(\)", it):
                    w.append("'%s' iteration has no direct equivalent in every language; review the output." % it)
                nodes.append({"t": "foreach", "var": var, "iter": it, "body": body})
            continue
        m = re.match(r"(?:async\s+)?def\s+(\w+)\s*\((.*)\)\s*(?:->\s*(.+))?$", head)
        if m:
            body, pos = _py_body(items, pos + 1, ind, inline, w)
            ret = {"int": "int", "float": "float", "str": "str", "bool": "bool", "None": "void"}.get((m.group(3) or "").strip())
            nodes.append({"t": "func", "name": m.group(1), "params": _parse_params(m.group(2)), "ret": ret, "body": body})
            continue
        if re.match(r"(class|try|except|finally|with|async)\b", head):
            body, pos = _py_body(items, pos + 1, ind, inline, w)
            w.append("Unsupported construct '%s' was kept as a comment." % head.split()[0])
            nodes.append({"t": "raw", "text": text})
            continue
        pos += 1
        nodes.extend(_py_simple(text, w))
    return nodes, pos


ASSIGN_PY = re.compile(r"^([A-Za-z_][\w.]*(?:\[[^\]]*\])*|[A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)+)\s*(\*\*|//|\+|-|\*|/|%|\||&|\^|<<|>>)?=(?!=)\s*(.+)$", re.S)


def _py_simple(text, w):
    out = []
    for t in split_top(text, ";"):
        t = t.strip()
        if not t:
            continue
        if re.match(r"(import|from)\s", t) or t in ("pass",) or t.startswith("del "):
            continue
        if t == "break" or t == "continue":
            out.append({"t": t}); continue
        m = re.match(r"return\b\s*(.*)$", t)
        if m:
            out.append({"t": "return", "expr": m.group(1).strip() or None}); continue
        m = re.match(r"print\s*\((.*)\)$", t, re.S)
        if m:
            args, end, sep = [], "\n", " "
            for a in split_top(m.group(1)):
                km = re.match(r"^(end|sep|file|flush)\s*=\s*(.+)$", a)
                if km:
                    if km.group(1) == "end": end = _literal_str(km.group(2), "\n")
                    if km.group(1) == "sep": sep = _literal_str(km.group(2), " ")
                elif a:
                    args.append(a)
            out.append({"t": "print", "args": args, "end": end, "sep": sep}); continue
        m = ASSIGN_PY.match(t)
        if m:
            lhs, op, rhs = m.group(1), m.group(2), m.group(3).strip()
            if "," in lhs:
                out.append({"t": "multi", "targets": [x.strip() for x in lhs.split(",")], "exprs": split_top(rhs)}); continue
            if op:
                out.append({"t": "aug", "target": lhs, "op": op, "expr": rhs})
            else:
                out.append(make_assign(lhs, rhs))
            continue
        out.append({"t": "expr", "expr": t})
    return out


# =========================================================================== C++ / JS
def split_clike(src):
    toks, buf, i, n, depth = [], [], 0, len(src), 0

    def flush_stmt():
        text = "".join(buf).strip()
        buf.clear()
        if text:
            toks.append(("stmt", text))

    while i < n:
        c = src[i]
        if c in "\"'`":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\":
                    j += 1
                j += 1
            buf.append(src[i:j + 1]); i = j + 1
            continue
        if src.startswith("//", i):
            j = src.find("\n", i); j = n if j == -1 else j
            toks.append(("comment", src[i + 2:j].strip())); i = j
            continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j == -1 else j
            for ln in src[i + 2:j].splitlines():
                if ln.strip().strip("*").strip():
                    toks.append(("comment", ln.strip().strip("*").strip()))
            i = j + 2
            continue
        if c == "#" and not "".join(buf).strip():
            j = src.find("\n", i); j = n if j == -1 else j
            toks.append(("pp", src[i:j])); i = j
            continue
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
        if c == "{" and depth == 0:
            text = "".join(buf).strip()
            if text and (text[-1] in "=,{(" or text.endswith("return")):
                d, j = 1, i + 1
                while j < n and d:
                    if src[j] in "\"'":
                        q = src[j]; j += 1
                        while j < n and src[j] != q:
                            j += 2 if src[j] == "\\" else 1
                    d += src[j] == "{"; d -= src[j] == "}"
                    j += 1
                buf.append(src[i:j]); i = j
                continue
            buf.clear()
            toks.append(("open", text)); i += 1
            continue
        if c == "}" and depth == 0:
            flush_stmt()
            toks.append(("close",)); i += 1
            continue
        if c == ";" and depth == 0:
            flush_stmt(); i += 1
            continue
        buf.append(c); i += 1
    flush_stmt()
    return toks


def _expand_single(toks):
    out = []
    for tk in toks:
        if tk[0] != "stmt":
            out.append(tk); continue
        text = tk[1]
        m = re.match(r"^(if|while|for)\s*\(", text)
        prefix = ""
        if text.startswith("else"):
            rest = text[4:].strip()
            if rest.startswith("if") and re.match(r"^if\s*\(", rest):
                prefix, text, m = "else ", rest, re.match(r"^(if)\s*\(", rest)
            elif rest and not rest.startswith("if"):
                out += [("open", "else"), ("stmt", rest), ("close",)]
                continue
            elif not rest:
                out.append(("open", "else")); continue
        if m:
            start = text.index("(")
            depth = 0
            for i in range(start, len(text)):
                depth += text[i] == "("; depth -= text[i] == ")"
                if depth == 0:
                    break
            head, rest = text[:i + 1], text[i + 1:].strip()
            if rest:
                out += [("open", prefix + head), ("stmt", rest), ("close",)]
                continue
        out.append(tk)
    return out


CPP_DECL = re.compile(
    r"^(?:(?:const|static|unsigned|signed|long|short)\s+)*"
    r"(?:(?:std::)?(?:vector|array)\s*<[\w:<>,\s*]*>|(?:std::)?(?:string|int|long|short|float|double|bool|char|auto|size_t)|int64_t|uint64_t|int32_t)"
    r"\s*[&*]?\s+(?=\w)")


def _cl_header(text, lang, w):
    t = text.strip()
    if t == "else":
        return {"k": "else"}
    m = re.match(r"^else\s+if\s*\((.*)\)$", t, re.S)
    if m:
        return {"k": "elif", "cond": to_py_expr(m.group(1), lang)}
    m = re.match(r"^if\s*\((.*)\)$", t, re.S)
    if m:
        return {"k": "if", "cond": to_py_expr(m.group(1), lang)}
    m = re.match(r"^while\s*\((.*)\)$", t, re.S)
    if m:
        return {"k": "while", "cond": to_py_expr(m.group(1), lang)}
    m = re.match(r"^for\s*\((.*)\)$", t, re.S)
    if m:
        return _cl_for(m.group(1), lang, w)
    m = re.match(r"^(?:async\s+)?function\s*(\w+)\s*\((.*)\)$", t, re.S)
    if m:
        return {"k": "func", "name": m.group(1), "params": _cl_params(m.group(2), lang), "ret": None}
    m = re.match(r"^(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\((.*)\)\s*=>$", t, re.S)
    if m:
        return {"k": "func", "name": m.group(1), "params": _cl_params(m.group(2), lang), "ret": None}
    m = re.match(r"^(?P<ret>[\w:<>,*&\s]+?)\s+(?P<name>\w+)\s*\((?P<p>.*)\)\s*(?:const)?\s*(?:noexcept)?$", t, re.S)
    if m and m["ret"].split()[0] not in CTRL and lang == "cpp":
        return {"k": "func", "name": m["name"], "params": _cl_params(m["p"], lang), "ret": neutral_type(m["ret"])}
    w.append("Unsupported block '%s' was kept as a comment." % t.split("(")[0].strip())
    return {"k": "unsupported", "text": t}


def _cl_params(raw, lang):
    params = []
    for p in split_top(raw):
        if not p:
            continue
        default = None
        if "=" in p:
            p, default = [x.strip() for x in p.split("=", 1)]
            default = to_py_expr(default, lang)
        m = re.match(r"^(?P<type>.*?)[\s&*]*(?P<name>\w+)$", p.strip())
        if not m:
            continue
        typ = neutral_type(m["type"]) if m["type"].strip() else None
        params.append({"name": m["name"], "type": typ, "default": default})
    return params


def _cl_for(inner, lang, w):
    parts = split_top(inner, ";")
    if len(parts) == 3:
        init, cond, upd = parts
        im = re.match(r"^(?:(?:int|long|size_t|auto|let|var|const)\s+)?(\w+)\s*=\s*(.+)$", init)
        cm = re.match(r"^(\w+)\s*(<=|<|>=|>)\s*(.+)$", cond)
        um = re.match(r"^(?:(\w+)\s*(\+\+|--)|(\+\+|--)\s*(\w+)|(\w+)\s*(\+=|-=)\s*(.+))$", upd)
        if im and cm and um and im[1] == cm[1]:
            var = im[1]
            if um[1] == var or um[4] == var or um[5] == var:
                step = "1" if (um[2] == "++" or um[3] == "++") else "-1" if (um[2] == "--" or um[3] == "--") else \
                    (to_py_expr(um[7], lang) if um[6] == "+=" else "-" + to_py_expr(um[7], lang))
                op, bound = cm[2], to_py_expr(cm[3], lang)
                neg = step.startswith("-")
                if (op in ("<", "<=") and not neg) or (op in (">", ">=") and neg):
                    stop = bound
                    if op == "<=":
                        stop = str(int(bound) + 1) if re.fullmatch(r"-?\d+", bound) else bound + " + 1"
                    if op == ">=":
                        stop = str(int(bound) - 1) if re.fullmatch(r"-?\d+", bound) else bound + " - 1"
                    return {"k": "for_range", "var": var, "start": to_py_expr(im[2], lang), "stop": stop, "step": step}
        ctx = {"types": {}}
        return {"k": "for_c", "init": _cl_stmt(init, lang, ctx, w), "cond": to_py_expr(cond, lang) or "True",
                "update": _cl_stmt(upd, lang, ctx, w)}
    m = re.match(r"^(?:const\s+)?(?:auto|[\w:<>]+|let|var)\s*&?\s*(\w+)\s*(?::|of)\s*(.+)$", inner.strip(), re.S)
    if m:
        return {"k": "foreach", "var": m.group(1), "iter": to_py_expr(m.group(2), lang)}
    w.append("Unsupported for-loop header '%s'." % inner)
    return {"k": "unsupported", "text": "for (%s)" % inner}


def _cl_declarators(rest, vtype, lang, ctx, w):
    nodes = []
    for d in split_top(rest):
        m = re.match(r"^(\w+)\s*(\[[^\]]*\])?\s*(?:=\s*(.+)|\{(.*)\}|\((.*)\))?$", d, re.S)
        if not m:
            w.append("Could not parse declaration '%s'." % d)
            nodes.append({"t": "raw", "text": d}); continue
        name, arr, val, binit, pinit = m.groups()
        if arr and not val and binit is None:
            n = arr.strip("[] ")
            val = None
            nodes.append(make_assign(name, "[0] * %s" % to_py_expr(n, lang) if n else "[]", "list"))
            ctx["types"][name] = "list"
            continue
        if binit is not None:
            val = "[%s]" % ",".join(to_py_expr(x, lang) for x in split_top(binit)) if binit.strip() else "[]"
            vtype = "list" if vtype is None or vtype == "list" else vtype
        elif pinit is not None:
            val = to_py_expr(pinit, lang)
        elif val is not None:
            val = to_py_expr(val, lang)
        ctx["types"][name] = vtype
        if vtype == "int":
            exprs.INT_VARS.add(name)
        if val is None:
            if vtype == "list":
                nodes.append({"t": "assign", "target": name, "expr": "[]", "vtype": "list"})
            continue
        if vtype is None and re.fullmatch(r"\[.*\]", val, re.S):
            vtype = "list"
        nodes.append(make_assign(name, val, vtype))
    return nodes


def _cl_stmt(text, lang, ctx, w):
    t = text.strip().rstrip(";").strip()
    if not t:
        return []
    if re.match(r"(using\s|import\s|from\s)|^['\"]use strict['\"]$", t):
        return []
    if t in ("break", "continue"):
        return [{"t": t}]
    m = re.match(r"^return\b\s*(.*)$", t, re.S)
    if m:
        return [{"t": "return", "expr": to_py_expr(m.group(1), lang) or None}]
    m = re.match(r"^(?:std::)?(?:cout|cerr)\s*<<\s*(.*)$", t, re.S)
    if m:
        parts = split_top(m.group(1), "<<")
        end = ""
        if parts and parts[-1] in ("endl", "std::endl"):
            parts.pop(); end = "\n"
        elif parts and re.fullmatch(r'"(.*)\\n"', parts[-1]):
            parts[-1] = '"%s"' % parts[-1][1:-3]; end = "\n"
            if parts[-1] == '""':
                parts.pop()
        return [{"t": "print", "args": [to_py_expr(p, lang) for p in parts], "end": end, "sep": ""}]
    m = re.match(r"^console\.(?:log|error|info|warn)\s*\((.*)\)$", t, re.S)
    if m:
        return [{"t": "print", "args": [to_py_expr(a, lang) for a in split_top(m.group(1)) if a], "end": "\n", "sep": " "}]
    m = re.match(r"^console\.log\s*\(\s*\[(.*)\]\.join\((\"[^\"]*\")\)\s*\)$", t, re.S)
    if m:
        return [{"t": "print", "args": [to_py_expr(a, lang) for a in split_top(m.group(1)) if a], "end": "\n", "sep": _literal_str(m.group(2), " ")}]
    m = re.match(r"^process\.stdout\.write\s*\(\s*\[(.*)\]\.join\((\"[^\"]*\")\)\s*(?:\+\s*(\".*\"))?\s*\)$", t, re.S)
    if m:
        return [{"t": "print", "args": [to_py_expr(a, lang) for a in split_top(m.group(1)) if a],
                 "end": _literal_str(m.group(3), "") if m.group(3) else "", "sep": _literal_str(m.group(2), " ")}]
    m = re.match(r"^process\.stdout\.write\s*\((.*)\)$", t, re.S)
    if m:
        return [{"t": "print", "args": [to_py_expr(m.group(1), lang)], "end": "", "sep": " "}]
    m = re.match(r"^(?:std::)?cin\s*>>\s*(.*)$", t, re.S)
    if m:
        return [{"t": "input", "name": n, "prompt": "", "cast": ctx["types"].get(n)} for n in split_top(m.group(1), ">>")]
    m = re.match(r"^getline\s*\(\s*(?:std::)?cin\s*(?:>>\s*ws)?\s*,\s*(\w+)\s*\)$", t)
    if m:
        return [{"t": "input", "name": m.group(1), "prompt": "", "cast": "str"}]
    m = re.match(r"^(?:(?:let|const|var)\s*)?\[([^\]]*)\]\s*=\s*\[(.*)\]$", t, re.S)
    if m:
        return [{"t": "multi", "targets": [x.strip() for x in m.group(1).split(",")], "exprs": [to_py_expr(x, lang) for x in split_top(m.group(2))]}]
    m = re.match(r"^(?:let|const|var)\s+(.*)$", t, re.S)
    if m:
        return _cl_declarators(m.group(1), None, lang, ctx, w)
    if lang == "cpp":
        m = CPP_DECL.match(t)
        if m:
            return _cl_declarators(t[m.end():], neutral_type(m.group(0)), lang, ctx, w)
    m = re.match(r"^([A-Za-z_][\w.]*(?:\[[^\]]*\])*)\s*(\+\+|--)$", t) or re.match(r"^(\+\+|--)\s*([A-Za-z_][\w.]*(?:\[[^\]]*\])*)$", t)
    if m:
        g = m.groups()
        target, op = (g[0], g[1]) if g[1] in ("++", "--") else (g[1], g[0])
        return [{"t": "aug", "target": target, "op": "+" if op == "++" else "-", "expr": "1"}]
    m = re.match(r"^([A-Za-z_][\w.]*(?:\[[^\]]*\])*)\s*(\*\*|\+|-|\*|/|%|&|\||\^|<<|>>)?=(?!=)\s*(.+)$", t, re.S)
    if m:
        lhs, op, rhs = m.group(1), m.group(2), to_py_expr(m.group(3), lang)
        if op:
            if op == "/" and lang == "cpp" and ctx["types"].get(lhs) == "int":
                op = "//"
            return [{"t": "aug", "target": lhs, "op": op, "expr": rhs}]
        return [make_assign(lhs, rhs, ctx["types"].get(lhs))]
    return [{"t": "expr", "expr": to_py_expr(t, lang)}]


def _last_if(nodes):
    cand = [n for n in nodes if n["t"] != "comment"]
    if not cand or cand[-1]["t"] != "if":
        return None
    cur = cand[-1]
    while cur["orelse"] and len(cur["orelse"]) == 1 and cur["orelse"][0].get("_elif"):
        cur = cur["orelse"][0]
    return cur


def _cl_block(toks, pos, lang, w, ctx):
    nodes = []
    while pos < len(toks):
        tk = toks[pos]; pos += 1
        kind = tk[0]
        if kind == "close":
            return nodes, pos
        if kind == "comment":
            nodes.append({"t": "comment", "text": tk[1]}); continue
        if kind == "pp":
            continue
        if kind == "stmt":
            nodes.extend(_cl_stmt(tk[1], lang, ctx, w)); continue
        h = _cl_header(tk[1], lang, w)
        body, pos = _cl_block(toks, pos, lang, w, ctx)
        k = h["k"]
        if k == "if":
            nodes.append({"t": "if", "cond": strip_outer_parens(h["cond"]), "body": body, "orelse": []})
        elif k in ("elif", "else"):
            tail = _last_if(nodes)
            if tail is None:
                w.append("'else' without matching 'if' was skipped.")
            elif k == "elif":
                tail["orelse"] = [{"t": "if", "cond": strip_outer_parens(h["cond"]), "body": body, "orelse": [], "_elif": True}]
            else:
                tail["orelse"] = body
        elif k == "while":
            nodes.append({"t": "while", "cond": strip_outer_parens(h["cond"]), "body": body})
        elif k == "for_range":
            nodes.append({**{x: h[x] for x in ("var", "start", "stop", "step")}, "t": "for_range", "body": body})
        elif k == "for_c":
            nodes.append({"t": "for_c", "init": h["init"], "cond": h["cond"], "update": h["update"], "body": body})
        elif k == "foreach":
            nodes.append({"t": "foreach", "var": h["var"], "iter": h["iter"], "body": body})
        elif k == "func":
            if h["name"] == "main":
                while body and body[-1]["t"] == "return":
                    body.pop()
                nodes.extend(body)
            else:
                nodes.append({"t": "func", "name": h["name"], "params": h["params"], "ret": h["ret"], "body": body})
        else:
            nodes.append({"t": "raw", "text": h["text"]})
    return nodes, pos


def parse_clike(src, lang):
    toks = [t for t in split_clike(src) if not (t[0] == "comment" and t[1].startswith("Generated by Kakehashira"))]
    toks = _expand_single(toks)
    w, ctx = [], {"types": {}}
    exprs.INT_VARS.clear()
    nodes, _ = _cl_block(toks, 0, lang, w, ctx)
    return nodes, w
