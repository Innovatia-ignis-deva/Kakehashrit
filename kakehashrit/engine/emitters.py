"""Emitters: language-neutral IR -> Python / C++ / JavaScript source."""
import json
import re

from .exprs import from_py_expr, protect_strings, split_top

IND = "    "
CPP_TYPE = {"int": "int", "float": "double", "str": "string", "bool": "bool", "list": "vector<int>", "void": "void"}


def _has_value_return(nodes):
    for n in nodes:
        if n["t"] == "return" and n.get("expr"):
            return True
        for key in ("body", "orelse"):
            if key in n and isinstance(n[key], list) and _has_value_return(n[key]):
                return True
    return False


def _return_exprs(nodes):
    out = []
    for n in nodes:
        if n["t"] == "return" and n.get("expr"):
            out.append(n["expr"])
        for key in ("body", "orelse"):
            if key in n and isinstance(n[key], list):
                out.extend(_return_exprs(n[key]))
    return out


class Base:
    def __init__(self):
        self.out, self.scopes, self.warn = [], [set()], []

    def declared(self, name):
        return any(name in s for s in self.scopes)

    def declare(self, name):
        self.scopes[-1].add(name)

    def emit(self, line, ind):
        self.out.append((IND * ind + line) if line else "")

    def block(self, nodes, ind, preload=(), scope=True):
        if scope:
            self.scopes.append(set(preload))
        for n in nodes:
            self.node(n, ind)
        if scope:
            self.scopes.pop()

    def node(self, n, ind):
        getattr(self, "n_" + n["t"], self.n_raw)(n, ind)

    def lines_of(self, nodes):
        saved, self.out = self.out, []
        for n in nodes:
            self.node(n, 0)
        res, self.out = self.out, saved
        return [l.strip() for l in res]


# ============================================================================ PYTHON
class PyGen(Base):
    def E(self, e):
        return e

    def block(self, nodes, ind, preload=(), scope=True):
        if not nodes:
            self.emit("pass", ind)
        super().block(nodes, ind, preload, scope)

    def n_comment(self, n, ind): self.emit("# " + n["text"], ind)
    def n_raw(self, n, ind): self.emit("# [unsupported] " + n["text"].replace("\n", " "), ind)
    def n_break(self, n, ind): self.emit("break", ind)
    def n_continue(self, n, ind): self.emit("continue", ind)
    def n_expr(self, n, ind): self.emit(n["expr"], ind)
    def n_return(self, n, ind): self.emit("return" + (" " + n["expr"] if n.get("expr") else ""), ind)
    def n_assign(self, n, ind): self.emit("%s = %s" % (n["target"], n["expr"]), ind)
    def n_aug(self, n, ind): self.emit("%s %s= %s" % (n["target"], n["op"], n["expr"]), ind)
    def n_multi(self, n, ind): self.emit("%s = %s" % (", ".join(n["targets"]), ", ".join(n["exprs"])), ind)

    @staticmethod
    def _merge(args):
        """cout-style pieces (sep='') -> one f-string, when it can be done safely."""
        import ast
        body = ""
        for a in args:
            try:
                v = ast.literal_eval(a)
            except Exception:
                v = None
            if isinstance(v, str) and not a.startswith(("f", "F")):
                body += json.dumps(v, ensure_ascii=False)[1:-1].replace("{", "{{").replace("}", "}}")
            else:
                if re.search(r"[\"'\\]", a):
                    return None
                body += "{%s}" % a
        return 'f"%s"' % body

    def n_print(self, n, ind):
        a = list(n["args"])
        if n["sep"] == "" and len(a) > 1:
            merged = self._merge(a)
            if merged:
                a = [merged]
                n = dict(n, sep=" ")
        if n["sep"] != " " and len(n["args"]) > 1 and len(a) > 1:
            a.append("sep=%r" % n["sep"])
        if n["end"] != "\n":
            a.append("end=%r" % n["end"])
        self.emit("print(%s)" % ", ".join(a), ind)

    def n_input(self, n, ind):
        call = "input(%s)" % n["prompt"]
        if n.get("cast") in ("int", "float"):
            call = "%s(%s)" % (n["cast"], call)
        self.emit("%s = %s" % (n["name"], call), ind)

    def n_if(self, n, ind):
        self.emit("if %s:" % n["cond"], ind)
        self.block(n["body"], ind + 1)
        o = n["orelse"]
        while o:
            if len(o) == 1 and o[0]["t"] == "if" and o[0].get("_elif"):
                self.emit("elif %s:" % o[0]["cond"], ind)
                self.block(o[0]["body"], ind + 1)
                o = o[0]["orelse"]
            else:
                self.emit("else:", ind)
                self.block(o, ind + 1)
                break

    def n_while(self, n, ind):
        self.emit("while %s:" % n["cond"], ind)
        self.block(n["body"], ind + 1)

    def n_for_range(self, n, ind):
        a, b, c = n["start"], n["stop"], n["step"]
        rng = b if (a == "0" and c == "1") else "%s, %s" % (a, b) if c == "1" else "%s, %s, %s" % (a, b, c)
        self.emit("for %s in range(%s):" % (n["var"], rng), ind)
        self.block(n["body"], ind + 1)

    def n_foreach(self, n, ind):
        self.emit("for %s in %s:" % (n["var"], n["iter"]), ind)
        self.block(n["body"], ind + 1)

    def n_for_c(self, n, ind):
        for x in n["init"]:
            self.node(x, ind)
        self.emit("while %s:" % n["cond"], ind)
        self.block(n["body"] + n["update"], ind + 1)

    def n_func(self, n, ind):
        ps = ", ".join(p["name"] + ("=%s" % p["default"] if p.get("default") else "") for p in n["params"])
        self.emit("def %s(%s):" % (n["name"], ps), ind)
        self.block(n["body"], ind + 1)
        self.emit("", ind)


# ============================================================================ C-LIKE
class CGen(Base):
    def __init__(self, lang):
        super().__init__()
        self.lang = lang
        self.cpp = lang == "cpp"
        self.types, self.tmp = {}, 0

    def E(self, e):
        strvars = {k for k, v in self.types.items() if v == "string"}
        return from_py_expr(e, self.lang, strvars)

    def wrap(self, e):
        prot, _ = protect_strings(e)
        if re.search(r"[<>]|==|!=|&&|\|\||\?", prot) and not (e.startswith("(") and e.endswith(")")):
            return "(%s)" % e
        return e

    def inline(self, nodes):
        return ", ".join(l.rstrip(";") for l in self.lines_of(nodes))

    def infer(self, expr):
        e = expr.strip()
        if re.fullmatch(r"-?\d+", e): return "int"
        if re.fullmatch(r"-?\d*\.\d+|-?\d+\.\d*", e): return "double"
        if e in ("True", "False"): return "bool"
        if re.match(r"^f?[\"']", e) or e.startswith("str("): return "string"
        if re.match(r"^(len|int)\(", e): return "int"
        if re.match(r"^(float|math\.)", e): return "double"
        if e.startswith("[") and e.endswith("]"):
            inner = split_top(e[1:-1])[0] if e[1:-1].strip() else ""
            return "vector<%s>" % (self.infer(inner) if inner and self.infer(inner) != "auto" else "int")
        return "auto"

    def type_for(self, n):
        vt = n.get("vtype")
        if vt and vt in CPP_TYPE:
            if vt == "list":
                return self.infer(n["expr"]) if n["expr"].startswith("[") else "vector<int>"
            return CPP_TYPE[vt]
        return self.infer(n["expr"])

    def n_comment(self, n, ind): self.emit("// " + n["text"], ind)
    def n_raw(self, n, ind): self.emit("// [unsupported] " + n["text"].replace("\n", " "), ind)
    def n_break(self, n, ind): self.emit("break;", ind)
    def n_continue(self, n, ind): self.emit("continue;", ind)
    def n_expr(self, n, ind): self.emit(self.E(n["expr"]) + ";", ind)
    def n_return(self, n, ind): self.emit("return%s;" % (" " + self.E(n["expr"]) if n.get("expr") else ""), ind)

    def n_assign(self, n, ind):
        t, expr = n["target"], n["expr"]
        simple = re.fullmatch(r"[A-Za-z_]\w*", t)
        if simple and not self.declared(t):
            self.declare(t)
            if self.cpp:
                typ = self.type_for(n)
                self.types[t] = typ
                if typ.startswith("vector<") and expr.startswith("["):
                    inner = split_top(expr[1:-1]) if expr[1:-1].strip() else []
                    mul = re.fullmatch(r"\[(.+)\]\s*\*\s*(.+)", expr)
                    if mul:
                        self.emit("%s %s(%s, %s);" % (typ, t, self.E(mul[2]), self.E(mul[1])), ind)
                    elif inner:
                        self.emit("%s %s = {%s};" % (typ, t, ", ".join(self.E(x) for x in inner)), ind)
                    else:
                        self.emit("%s %s;" % (typ, t), ind)
                else:
                    self.emit("%s %s = %s;" % (typ, t, self.E(expr)), ind)
            else:
                self.emit("let %s = %s;" % (t, self.E(expr)), ind)
        else:
            self.emit("%s = %s;" % (t, self.E(expr)), ind)

    def n_aug(self, n, ind):
        t, op, e = n["target"], n["op"], n["expr"]
        if e == "1" and op in ("+", "-"):
            self.emit("%s%s%s;" % (t, op, op), ind)
        elif op == "//":
            self.emit(("%s /= %s;" % (t, self.E(e))) if self.cpp else "%s = Math.floor(%s / %s);" % (t, t, self.E(e)), ind)
        elif op == "**" and self.cpp:
            self.emit("%s = pow(%s, %s);" % (t, t, self.E(e)), ind)
        else:
            self.emit("%s %s= %s;" % (t, op, self.E(e)), ind)

    def n_multi(self, n, ind):
        ts, es = n["targets"], n["exprs"]
        if len(ts) != len(es):
            self.n_raw({"text": ", ".join(ts) + " = " + ", ".join(es)}, ind); return
        if self.cpp:
            base = self.tmp
            self.tmp += len(es)
            for i, e in enumerate(es):
                self.emit("auto _t%d = %s;" % (base + i, self.E(e)), ind)
            for i, t in enumerate(ts):
                self.n_assign({"target": t, "expr": "_t%d" % (base + i)}, ind)
        else:
            new = [t for t in ts if not self.declared(t)]
            for t in ts:
                self.declare(t)
            self.emit(("let [%s]" if len(new) == len(ts) else "[%s]") % ", ".join(ts) + " = [%s];" % ", ".join(self.E(e) for e in es), ind)

    def n_print(self, n, ind):
        args = [self.E(a) for a in n["args"]]
        if self.cpp:
            parts = []
            for i, a in enumerate(args):
                if i and n["sep"]:
                    parts.append(json.dumps(n["sep"]))
                parts.append(self.wrap(a))
            if n["end"] == "\n":
                parts.append("endl")
            elif n["end"]:
                parts.append(json.dumps(n["end"]))
            self.emit("cout << %s;" % " << ".join(parts) if parts else "cout;", ind)
        elif n["end"] == "\n" and (n["sep"] == " " or len(args) < 2):
            self.emit("console.log(%s);" % ", ".join(args), ind)
        elif n["end"] == "\n":
            self.emit("console.log([%s].join(%s));" % (", ".join(args), json.dumps(n["sep"])), ind)
        else:
            tail = (' + %s' % json.dumps(n["end"])) if n["end"] else ""
            self.emit("process.stdout.write([%s].join(%s)%s);" % (", ".join(args), json.dumps(n["sep"]), tail), ind)

    def n_input(self, n, ind):
        name, prompt, cast = n["name"], n["prompt"], n.get("cast")
        decl = not self.declared(name)
        self.declare(name)
        if self.cpp:
            typ = {"int": "int", "float": "double"}.get(cast, "string")
            self.types[name] = typ
            if prompt:
                self.emit("cout << %s;" % self.E(prompt), ind)
            if decl:
                self.emit("%s %s;" % (typ, name), ind)
            self.emit(("getline(cin >> ws, %s);" if typ == "string" else "cin >> %s;") % name, ind)
        else:
            call = "prompt(%s)" % self.E(prompt)
            call = {"int": "parseInt(%s)", "float": "parseFloat(%s)"}.get(cast, "%s") % call
            self.emit("%s%s = %s;" % ("let " if decl else "", name, call), ind)

    def n_if(self, n, ind):
        self.emit("if (%s) {" % self.E(n["cond"]), ind)
        self.block(n["body"], ind + 1)
        o = n["orelse"]
        while o:
            if len(o) == 1 and o[0]["t"] == "if" and o[0].get("_elif"):
                self.emit("} else if (%s) {" % self.E(o[0]["cond"]), ind)
                self.block(o[0]["body"], ind + 1)
                o = o[0]["orelse"]
            else:
                self.emit("} else {", ind)
                self.block(o, ind + 1)
                break
        self.emit("}", ind)

    def n_while(self, n, ind):
        self.emit("while (%s) {" % self.E(n["cond"]), ind)
        self.block(n["body"], ind + 1)
        self.emit("}", ind)

    def n_for_range(self, n, ind):
        v, st, sp = n["var"], n["step"], n["step"].strip()
        neg = sp.startswith("-")
        incr = "%s++" % v if sp == "1" else "%s--" % v if sp == "-1" else "%s %s= %s" % (v, "-" if neg else "+", self.E(sp.lstrip("-")))
        init = ("int %s = %s" if self.cpp else "let %s = %s") % (v, self.E(n["start"]))
        self.emit("for (%s; %s %s %s; %s) {" % (init, v, ">" if neg else "<", self.E(n["stop"]), incr), ind)
        self.block(n["body"], ind + 1, preload=[v])
        self.emit("}", ind)

    def n_foreach(self, n, ind):
        self.emit(("for (auto %s : %s) {" if self.cpp else "for (const %s of %s) {") % (n["var"], self.E(n["iter"])), ind)
        self.block(n["body"], ind + 1, preload=[n["var"]])
        self.emit("}", ind)

    def n_for_c(self, n, ind):
        self.scopes.append(set())
        init, upd = self.inline(n["init"]), self.inline(n["update"])
        self.emit("for (%s; %s; %s) {" % (init, self.E(n["cond"]), upd), ind)
        self.block(n["body"], ind + 1)
        self.emit("}", ind)
        self.scopes.pop()

    def n_func(self, n, ind):
        names = [p["name"] for p in n["params"]]
        if self.cpp:
            ps = ", ".join("%s %s%s" % (CPP_TYPE.get(p["type"], "auto"), p["name"], " = " + self.E(p["default"]) if p.get("default") else "") for p in n["params"])
            ret = CPP_TYPE.get(n.get("ret"))
            if not ret and _has_value_return(n["body"]):
                kinds = {self.infer(e) for e in _return_exprs(n["body"])}
                ret = "string" if "string" in kinds else "double" if kinds <= {"int", "double"} and "double" in kinds \
                    else kinds.pop() if len(kinds) == 1 else "auto"
            ret = ret or "void"
            self.emit("%s %s(%s) {" % (ret, n["name"], ps), ind)
        else:
            ps = ", ".join(p["name"] + (" = " + self.E(p["default"]) if p.get("default") else "") for p in n["params"])
            self.emit("function %s(%s) {" % (n["name"], ps), ind)
        self.block(n["body"], ind + 1, preload=names)
        self.emit("}", ind)
        self.emit("", ind)


# ============================================================================ drivers
def gen_python(nodes):
    g = PyGen()
    g.block(nodes, 0, scope=False) if nodes else None
    text = "\n".join(g.out).strip("\n") + "\n"
    if "math." in text:
        text = "import math\n\n" + text
    return text, g.warn


def gen_js(nodes):
    g = CGen("js")
    g.block(nodes, 0, scope=False)
    return "\n".join(g.out).strip("\n") + "\n", g.warn


def gen_cpp(nodes):
    g = CGen("cpp")
    funcs = [n for n in nodes if n["t"] == "func"]
    rest = [n for n in nodes if n["t"] != "func"]
    for f in funcs:
        g.node(f, 0)
    g.emit("int main() {", 0)
    g.scopes.append(set())
    for n in rest:
        g.node(n, 1)
    g.emit("return 0;", 1)
    g.emit("}", 0)
    body = "\n".join(g.out).strip("\n")
    inc = ["iostream"]
    if re.search(r"\bstring\b|to_string|getline", body): inc.append("string")
    if "vector<" in body: inc.append("vector")
    if re.search(r"\b(sqrt|floor|ceil|sin|cos|tan|exp|log|pow|M_PI|abs)\b", body): inc.append("cmath")
    if re.search(r"\bfind\(|\b(max|min)\(", body): inc.append("algorithm")
    head = "// Generated by Kakehashira - compile with: g++ -std=c++20 file.cpp -o app\n"
    head += "".join("#include <%s>\n" % i for i in inc) + "using namespace std;\n\n"
    return head + body + "\n", g.warn


def generate(nodes, lang):
    return {"python": gen_python, "cpp": gen_cpp, "js": gen_js}[lang](nodes)
