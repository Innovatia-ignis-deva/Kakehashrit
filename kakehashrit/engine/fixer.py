"""Auto-fix for silly syntax slips: typos, missing colons/semicolons, wrong separators, unbalanced brackets."""
import difflib
import re

from .exprs import protect_strings

PY_WORDS = """print input len range int float str list dict set tuple bool return def class if elif else while for in import from break
continue pass True False None and or not try except finally with as lambda open sum min max abs sorted enumerate zip map filter round type
isinstance append extend insert remove pop sort reverse join split strip upper lower replace format keys values items math random os sys
global nonlocal yield raise assert del is self __init__ __name__ __main__""".split()
CPP_WORDS = """cout cin endl include iostream using namespace std int double float char string bool void return if else while for do break
continue vector push_back pop_back size main auto const class struct switch case default true false sqrt pow abs floor ceil getline
printf scanf long short unsigned static cerr sort begin end map set include cmath algorithm cstdio string nullptr new delete""".split()
JS_WORDS = """console log function return if else while for let const var true false null undefined length push pop shift Math
parseInt parseFloat typeof class new this switch case break continue alert prompt document write String Number Array Object Boolean
Date JSON stringify parse floor ceil sqrt random require module exports async await import export from of in do try catch finally
throw toUpperCase toLowerCase trim split join map filter reduce includes indexOf slice""".split()

WORDS = {"python": PY_WORDS, "cpp": CPP_WORDS, "js": JS_WORDS}
COMMON = {
    "python": {"pritn": "print", "prnt": "print", "pirnt": "print", "prin": "print", "retrun": "return", "reutrn": "return", "esle": "else",
               "eles": "else", "elsif": "elif", "elseif": "elif", "whlie": "while", "wihle": "while", "fro": "for", "improt": "import",
               "imoprt": "import", "calss": "class", "ture": "True", "flase": "False", "true": "True", "false": "False", "none": "None",
               "lenght": "len", "inpt": "input", "iput": "input", "defn": "def", "fucntion": "def", "function": "def", "rnage": "range",
               "raneg": "range", "Print": "print", "Input": "input"},
    "cpp": {"cuot": "cout", "coutt": "cout", "ciin": "cin", "cin": "cin", "retrun": "return", "reutrn": "return", "esle": "else",
            "whlie": "while", "wihle": "while", "incldue": "include", "inlcude": "include", "usign": "using", "namepsace": "namespace",
            "nampespace": "namespace", "strng": "string", "stirng": "string", "itn": "int", "doubel": "double", "boolean": "bool",
            "vecotr": "vector", "vectr": "vector", "ture": "true", "flase": "false", "True": "true", "False": "false", "String": "string",
            "elif": "else if", "Cout": "cout", "Cin": "cin", "pushback": "push_back", "mian": "main", "edl": "endl", "endl1": "endl"},
    "js": {"consol": "console", "cosole": "console", "conole": "console", "Console": "console", "fucntion": "function", "funtion": "function",
           "fuction": "function", "functon": "function", "retrun": "return", "reutrn": "return", "esle": "else", "whlie": "while",
           "wihle": "while", "ture": "true", "flase": "false", "True": "true", "False": "false", "lenght": "length", "lengh": "length",
           "legth": "length", "cosnt": "const", "conts": "const", "tl": "let", "elif": "else if", "Math.floor": "Math.floor",
           "None": "null", "print": "console.log"},
}
IDENT = re.compile(r"[A-Za-z_]\w*")
HEAD_PY = re.compile(r"^(if|elif|else|for|while|def|class|try|except|finally|with)\b")


class Fixer:
    def __init__(self, code, lang):
        self.lang = lang
        self.lines = code.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        self.fixes = []

    def note(self, i, msg):
        self.fixes.append((i + 1, msg))

    # ------------------------------------------------------------------ helpers
    def user_names(self):
        txt = "\n".join(self.lines)
        names = set(re.findall(r"\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*[-+*/%]?=(?!=)", txt))
        names |= set(re.findall(r"\b(?:def|function|class|let|const|var|import|struct)\s+(\w+)", txt))
        names |= set(re.findall(r"\bfor\s+(\w+)\s+in\b", txt))
        names |= set(re.findall(r"\b(?:int|double|float|char|bool|string|auto|long|size_t|void)\s*[&*]?\s+(\w+)", txt))
        names |= set(re.findall(r"\b(?:int|double|float|char|bool|string|auto)\s+\w+\s*\(([^)]*)\)", txt) and [])
        for plist in re.findall(r"(?:def|function)\s+\w+\s*\(([^)]*)\)", txt):
            names |= set(IDENT.findall(plist))
        for plist in re.findall(r"\b\w+\s+\w+\s*\(([^)]*)\)\s*\{", txt):
            names |= set(IDENT.findall(plist))
        return names

    # ------------------------------------------------------------------ passes
    def pass_chars(self):
        for i, l in enumerate(self.lines):
            n = l.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'").replace("\u00a0", " ")
            if n != l:
                self.note(i, "Replaced smart quotes / non-breaking spaces with plain characters.")
            if self.lang == "python" and "\t" in n:
                n = n.replace("\t", "    "); self.note(i, "Converted tabs to 4 spaces.")
            self.lines[i] = n

    def pass_spelling(self):
        words = WORDS[self.lang]
        lower = {w.lower(): w for w in words}
        known = self.user_names() | set(words)
        for i, line in enumerate(self.lines):
            s, store = protect_strings(line)
            if s.lstrip().startswith(("#include", "//")) and self.lang != "python":
                if s.lstrip().startswith("//"):
                    continue
            if self.lang == "python" and s.lstrip().startswith("#"):
                continue

            def sub(m):
                t = m.group(0)
                if t.startswith("__S") or t in known:
                    return t
                before, after = s[:m.start()].rstrip(), s[m.end():].lstrip()
                attr = before.endswith(".")
                first = not before or before.endswith(("{", "}", ";", ":")) and not attr
                if self.lang == "js" and t == "print" and not after.startswith("("):
                    return t
                cand = COMMON[self.lang].get(t)
                position_ok = after.startswith(("(", "<<", ">>")) or first or before.endswith("<") or before.endswith("#include <")
                if cand is None and position_ok and len(t) >= 3 and not t.isupper():
                    hit = difflib.get_close_matches(t, words, n=1, cutoff=0.8)
                    cand = hit[0] if hit else lower.get(t.lower()) if t.lower() != t else None
                    if cand and cand == t:
                        cand = None
                if cand and cand != t and (position_ok or t in COMMON[self.lang]):
                    if attr and t in COMMON[self.lang] and cand in ("print",):
                        return t
                    self.note(i, "Fixed spelling: '%s' -> '%s'." % (t, cand))
                    return cand
                return t
            new = IDENT.sub(sub, s)
            if new != s:
                self.lines[i] = re.sub(r"__S(\d+)__", lambda m: ("f" if store[int(m[1])][0] else "") + store[int(m[1])][2], new)

    def _scan(self, s):
        """yield (index, char, paren_depth, bracket_depth) for protected text"""
        d = b = 0
        for k, c in enumerate(s):
            if c == "(": d += 1
            elif c == ")": d -= 1
            elif c == "[": b += 1
            elif c == "]": b -= 1
            yield k, c, d, b

    def pass_separators(self):
        """';' used instead of ',' inside brackets; ',' used instead of ';' at statement end; a;b splitting."""
        out, stack = [], []   # stack of 'block' | 'init' for braces
        i = 0
        lines = self.lines
        for i, line in enumerate(lines):
            s, store = protect_strings(line)
            code, cm = (s, "")
            if self.lang == "python":
                if "#" in s:
                    code, cm = s[:s.index("#")], s[s.index("#"):]
            elif "//" in s:
                code, cm = s[:s.index("//")], s[s.index("//"):]
            restore = lambda t: re.sub(r"__S(\d+)__", lambda m: ("f" if store[int(m[1])][0] else "") + store[int(m[1])][2], t)
            chars, changed = list(code), False
            is_for = bool(re.match(r"\s*for\b", code)) and self.lang != "python"
            depth = 0
            for k, c in enumerate(chars):
                if c in "([":
                    depth += 1
                elif c in ")]":
                    depth -= 1
                elif c == ";" and depth > 0 and not (is_for and depth == 1) and code[k + 1:].strip():
                    chars[k] = ","; changed = True
            code2 = "".join(chars)
            if changed:
                self.note(i, "Replaced ';' with ',' inside brackets.")
            # brace tracking for the comma-at-end fix
            for k, c in enumerate(code2):
                if c == "{":
                    prev = code2[:k].rstrip()
                    stack.append("init" if prev and prev[-1] in "=(,:[" or prev.endswith("return") else "block")
                elif c == "}" and stack:
                    stack.pop()
            line_new = restore(code2 + cm)
            if self.lang == "python":
                # a = 1; b = 2   -> two lines
                parts = [p for p in re.split(r";(?![^()]*\))", code2) if p.strip()]
                if len(parts) > 1 and not re.match(r"\s*(if|while|for|def|else|elif)\b.*:\s*$", code2):
                    ind = re.match(r"\s*", code2).group(0)
                    out.extend(restore(ind + p.strip()) for p in parts)
                    self.note(i, "Split statements joined by ';' onto separate lines.")
                    continue
            else:
                stripped = code2.rstrip()
                if stripped.endswith(",") and (not stack or stack[-1] == "block") and not any(c in stripped for c in "([{") or \
                        (stripped.endswith(",") and (not stack or stack[-1] == "block") and stripped.count("(") == stripped.count(")")
                         and stripped.count("[") == stripped.count("]")):
                    nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
                    if not nxt or re.match(r"(\}|cout|cin|return|console|let|const|var|if|for|while|int|double|string|bool|float|auto|char|vector|else|#|//)\b|^\}", nxt):
                        line_new = restore(stripped[:-1] + ";" + code2[len(stripped):] + cm)
                        self.note(i, "Replaced trailing ',' with ';'.")
            out.append(line_new)
        self.lines = out

    def pass_python_syntax(self):
        for i, line in enumerate(self.lines):
            if not line.strip() or line.strip().startswith("#"):
                continue
            s, store = protect_strings(line)
            comment = ""
            if "#" in s:
                s, comment = s[:s.index("#")], " " + s[s.index("#"):]
            orig = s
            ind = re.match(r"\s*", s).group(0)
            body = s.strip()
            body = re.sub(r";\s*$", "", body)
            body = re.sub(r"\belse\s+if\b", "elif", body)
            body = re.sub(r"\belseif\b", "elif", body)
            body = body.replace("&&", " and ").replace("||", " or ")
            body = re.sub(r"!(?!=)", "not ", body)
            body = re.sub(r"\btrue\b", "True", body); body = re.sub(r"\bfalse\b", "False", body)
            body = re.sub(r"\b(?:null|nullptr)\b", "None", body)
            body = re.sub(r"^(\w[\w.\[\]]*)\+\+$", r"\1 += 1", body); body = re.sub(r"^(\w[\w.\[\]]*)--$", r"\1 -= 1", body)
            body = re.sub(r"^print\s+(?!\()(.+)$", r"print(\1)", body)
            body = re.sub(r"\s*<>\s*", " != ", body)
            body = re.sub(r"\s+", " ", body) if False else body
            # '=' in conditions
            m = re.match(r"^(if|elif|while)\s+(.*?)(:?)$", body)
            if m:
                cond = m.group(2)
                depth, chars = 0, list(cond)
                for k, c in enumerate(cond):
                    depth += c in "(["; depth -= c in ")]"
                    if c == "=" and depth == 0 and (k == 0 or cond[k - 1] not in "=!<>:+-*/%") and (k + 1 >= len(cond) or cond[k + 1] != "="):
                        chars[k] = "=="
                if "".join(chars) != cond:
                    body = "%s %s%s" % (m.group(1), "".join(chars), m.group(3))
                    self.note(i, "Used '==' (comparison) instead of '=' in a condition.")
            # unbalanced brackets
            for o, c, name in (("(", ")", "parenthesis"), ("[", "]", "square bracket")):
                diff = body.count(o) - body.count(c)
                nxt_i = next((k for k in range(i + 1, len(self.lines)) if self.lines[k].strip()), None)
                nxt_ok = nxt_i is None or len(self.lines[nxt_i]) - len(self.lines[nxt_i].lstrip()) <= len(ind)
                if diff > 0 and nxt_ok and not body.rstrip(":").endswith((",", "(", "[", "+", "-", "*", "/", "=", "and", "or")):
                    mm = re.match(r"^(.*?)(\s*:?\s*)$", body)
                    body = mm.group(1) + c * diff + mm.group(2)
                    self.note(i, "Added %d missing closing %s." % (diff, name if diff == 1 else name + "s"))
                elif diff < 0:
                    for _ in range(-diff):
                        idx = body.rfind(c)
                        body = body[:idx] + body[idx + 1:]
                    self.note(i, "Removed %d extra closing %s." % (-diff, name if diff == -1 else name + "s"))
            # missing colon
            if HEAD_PY.match(body) and not body.endswith(":") and not re.match(r"^(if|elif|while|for|with|except)\b.*:\s*\S", body):
                body += ":"
                self.note(i, "Added the missing ':' at the end of the statement header.")
            new = ind + body
            if new != orig:
                if not any(ln == i + 1 for ln, msg in self.fixes):
                    self.note(i, "Converted C/JS-style syntax to Python.")
            self.lines[i] = re.sub(r"__S(\d+)__", lambda mm: ("f" if store[int(mm[1])][0] else "") + store[int(mm[1])][2], new + comment)
        # indentation after header
        for i, line in enumerate(self.lines[:-1]):
            if line.rstrip().endswith(":") and not line.strip().startswith("#"):
                j = next((k for k in range(i + 1, len(self.lines)) if self.lines[k].strip()), None)
                if j is None:
                    continue
                ind = len(line) - len(line.lstrip())
                if len(self.lines[j]) - len(self.lines[j].lstrip()) <= ind and not HEAD_PY.match(self.lines[j].strip()) \
                        and not self.lines[j].strip().startswith(("else", "elif", "except", "finally", "#")):
                    self.lines[j] = " " * (ind + 4) + self.lines[j].strip()
                    self.note(j, "Indented the line that follows a ':' header.")

    def pass_clike_syntax(self):
        lang = self.lang
        lines = self.lines
        stack = []
        for i, line in enumerate(lines):
            if not line.strip() or line.strip().startswith(("//", "/*", "*", "#")):
                continue
            s, store = protect_strings(line)
            comment = ""
            if "//" in s:
                s, comment = s[:s.index("//")], " " + s[s.index("//"):]
            ind = re.match(r"\s*", s).group(0)
            body = s.strip()
            orig = body
            body = re.sub(r"\belif\b", "else if", body)
            body = body.replace(" and ", " && ").replace(" or ", " || ")
            body = re.sub(r"\bnot\s+(?=[\w(])", "!", body)
            body = re.sub(r"\bTrue\b", "true", body); body = re.sub(r"\bFalse\b", "false", body)
            body = re.sub(r"\bNone\b", "null" if lang == "js" else "nullptr", body)
            if lang == "js":
                body = re.sub(r"=\s+>", "=>", body)
            if lang == "cpp":
                if re.match(r"^(std::)?cout\b", body) or re.match(r"^(std::)?cin\b", body):
                    op = "<<" if "cout" in body.split()[0] else ">>"
                    depth, chars, k = 0, [], 0
                    while k < len(body):
                        c = body[k]
                        depth += c in "("; depth -= c == ")"
                        if depth == 0 and c in "<>" and body[k:k + 2] not in ("<<", ">>") and (k == 0 or body[k - 1] not in "<>") and body[k:k + 1] != "=":
                            chars.append(op); k += 1; continue
                        if depth == 0 and body[k:k + 2] in ("<<", ">>") and body[k:k + 2] != op:
                            chars.append(op); k += 2; continue
                        chars.append(c); k += 1
                    body = "".join(chars)
            # '=' in conditions
            m = re.match(r"^((?:\}\s*)?(?:else\s+)?(?:if|while))\s*\((.*)$", body)
            if m:
                rest = m.group(2)
                depth, chars, end = 1, list(rest), len(rest)
                for k, c in enumerate(rest):
                    depth += c == "("; depth -= c == ")"
                    if depth == 0:
                        end = k; break
                    if c == "=" and depth == 1 and (k == 0 or rest[k - 1] not in "=!<>+-*/%&|^") and (k + 1 >= len(rest) or rest[k + 1] != "="):
                        chars[k] = "=="
                new_rest = "".join(chars)
                if new_rest != rest:
                    body = "%s (%s" % (m.group(1), new_rest)
                    self.note(i, "Used '==' (comparison) instead of '=' in a condition.")
            # bracket balance (round + square)
            for o, c, name in (("(", ")", "parenthesis"), ("[", "]", "square bracket")):
                diff = body.count(o) - body.count(c)
                if diff > 0 and o == "(" and lang == "cpp" and re.match(r"^(std::)?cout\b", body):
                    opens = []
                    for k, ch in enumerate(body):
                        if ch == "(":
                            opens.append(k)
                        elif ch == ")" and opens:
                            opens.pop()
                    j = body.find("<<", opens[-1]) if opens else -1
                    if j != -1:
                        body = body[:j].rstrip() + c * diff + " " + body[j:]
                        self.note(i, "Added %d missing closing parenthesis before '<<'." % diff)
                        continue
                if diff > 0:
                    m = re.match(r"^(.*?)(\s*[{;:]*\s*)$", body)
                    nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
                    if body.endswith((";", "{", ":")) or (not body.endswith((",", "(", "+", "-", "&&", "||", "<<")) and not nxt.startswith((")", "]", ".", "+", "<<"))):
                        body = m.group(1) + c * diff + m.group(2) if body.endswith((";", "{", ":")) else body + c * diff
                        self.note(i, "Added %d missing closing %s." % (diff, name if diff == 1 else name + "s"))
                elif diff < 0:
                    k = 0
                    while diff < 0:
                        idx = body.rfind(c)
                        body = body[:idx] + body[idx + 1:]
                        diff += 1; k += 1
                    self.note(i, "Removed %d extra closing %s." % (k, name if k == 1 else name + "s"))
            # brace stack for ';' insertion
            for k, ch in enumerate(body):
                if ch == "{":
                    prev = body[:k].rstrip()
                    stack.append("init" if prev and prev[-1] in "=(,:[" or prev.endswith("return") else "block")
                elif ch == "}" and stack:
                    stack.pop()
            top_is_block = not stack or stack[-1] == "block"
            starts_init = bool(re.search(r"=\s*\{[^}]*$", body))
            # missing semicolon
            nxt = next((l.strip() for l in lines[i + 1:] if l.strip()), "")
            needs = (
                top_is_block and not starts_init and body
                and not body.endswith((";", "{", ",", "(", "[", "+", "-", "*", "/", "=", "&&", "||", "?", ":", "<<", ">>", ".", "\\", "*/"))
                and not re.match(r"^(\}\s*)?(else|do|try|finally)$", body)
                and not re.match(r"^(case\b|default\s*:|public:|private:|protected:)", body)
                and not nxt.startswith(("{", ".", "+", "<<", "&&", "||", "?", ":"))
                and not re.match(r"^(\}\s*)?(else\s+)?(if|for|while|switch|catch)\b.*\)$", body)
                and not (lang == "js" and re.match(r"^(async\s+)?function\b", body))
                and not (lang == "js" and re.match(r"^(class|export|import)\b.*[\w}]$", body) and not body.startswith("import") and "=" not in body)
                and not (lang == "cpp" and re.match(r"^(?:(?:static|const|inline|unsigned)\s+)*[\w:<>,*&\s]+?\s+\w+\s*\([^;=]*\)\s*(const)?$", body) and re.match(r"^(void|int|double|float|bool|char|string|auto|long|vector<.*>|unsigned|static|inline)\b", body))
                and not body.startswith(("}", "#"))
                and not re.match(r"^(\}\s*)?(else)\s*$", body)
            )
            if body.endswith("}") and "=" in body and body.count("{") == body.count("}") and starts_init is False and re.search(r"=\s*\{", body):
                needs = True
            if needs:
                body += ";"
                self.note(i, "Added the missing ';' at the end of the statement.")
            elif top_is_block and re.search(r"[\w)\]\"']\s*$", body) is None:
                pass
            # lone comma at end replaced earlier. Done.
            self.lines[i] = ind + re.sub(r"__S(\d+)__", lambda mm: ("f" if store[int(mm[1])][0] else "") + store[int(mm[1])][2], body) + (re.sub(r"__S(\d+)__", lambda mm: store[int(mm[1])][2], comment))

    def pass_braces(self):
        if self.lang == "python":
            return
        txt = "\n".join(self.lines)
        s, _ = protect_strings(re.sub(r"//.*", "", txt))
        o, c = s.count("{"), s.count("}")
        if o > c:
            while self.lines and not self.lines[-1].strip():
                self.lines.pop()
            for _ in range(o - c):
                self.lines.append("}")
            self.note(len(self.lines) - 1, "Added %d missing closing brace(s) '}' at the end." % (o - c))
        elif c > o:
            removed = 0
            for idx in range(len(self.lines) - 1, -1, -1):
                if removed == c - o:
                    break
                if self.lines[idx].strip() in ("}", "};"):
                    self.note(idx, "Removed an extra closing brace '}'.")
                    del self.lines[idx]; removed += 1

    def pass_commas_in_lists(self):
        for i, line in enumerate(self.lines):
            s, store = protect_strings(line)
            if "[" not in s and "{" not in s:
                continue

            def fix(m):
                inner = m.group(2)
                if re.fullmatch(r"(?:\s*(?:-?\d+(?:\.\d+)?|__S\d+__)\s*,?)*", inner) and re.search(r"(?:\d|__)\s+(?=-?\d|__S)", inner):
                    items = re.findall(r"-?\d+(?:\.\d+)?|__S\d+__", inner)
                    return "%s%s%s" % (m.group(1)[0], ", ".join(items), m.group(3))
                return m.group(0)
            pat = r"(\[)([^\[\]]*)(\])" if not (self.lang != "python" and re.search(r"=\s*\{", s)) else r"(\{)([^{}]*)(\})"
            new = re.sub(pat, fix, s)
            if new != s:
                self.lines[i] = re.sub(r"__S(\d+)__", lambda m: ("f" if store[int(m[1])][0] else "") + store[int(m[1])][2], new)
                self.note(i, "Inserted missing commas between list items.")

    def pass_strings(self):
        for i, line in enumerate(self.lines):
            code = line
            if self.lang == "python" and code.strip().startswith("#") or code.strip().startswith("//"):
                continue
            q = None; k = 0; start = -1
            while k < len(code):
                c = code[k]
                if q:
                    if c == "\\":
                        k += 2; continue
                    if c == q:
                        q = None
                elif c in "\"'":
                    if c == "'" and self.lang == "python" and False:
                        pass
                    q, start = c, k
                elif c == "#" and self.lang == "python" or code[k:k + 2] == "//" and self.lang != "python":
                    break
                k += 1
            if q and q != "`":
                tail = re.search(r"[)\]};:,\s]*$", code).group(0)
                core = code[:len(code) - len(tail)] if tail else code
                self.lines[i] = core + q + tail
                self.note(i, "Closed an unterminated string literal.")

    def pass_includes(self):
        if self.lang != "cpp":
            return
        txt = "\n".join(self.lines)
        add = []
        def has(h): return re.search(r"#\s*include\s*<%s>" % h, txt)
        if re.search(r"\b(cout|cin|endl|cerr)\b", txt) and not has("iostream"): add.append("iostream")
        if re.search(r"\bvector\s*<", txt) and not has("vector"): add.append("vector")
        if re.search(r"(?<!\w)string\b", txt) and not has("string") and not has("iostream"): add.append("string")
        if re.search(r"\b(sqrt|pow|floor|ceil|fabs)\(", txt) and not has("cmath"): add.append("cmath")
        head = []
        for h in add:
            head.append("#include <%s>" % h)
            self.note(0, "Added missing '#include <%s>'." % h)
        uses = re.search(r"(?<!std::)\b(cout|cin|endl|vector|string)\b", txt) and not re.search(r"using\s+namespace\s+std", txt) and "std::" not in txt
        if uses:
            head.append("using namespace std;")
            self.note(0, "Added missing 'using namespace std;'.")
        if head:
            idx = max([k for k, l in enumerate(self.lines) if l.strip().startswith("#include")] + [-1]) + 1
            self.lines[idx:idx] = head

    def run(self):
        self.pass_chars()
        self.pass_spelling()
        self.pass_separators()
        self.pass_strings()
        if self.lang == "python":
            self.pass_python_syntax()
        else:
            self.pass_clike_syntax()
        self.pass_commas_in_lists()
        self.pass_braces()
        self.pass_includes()
        return "\n".join(self.lines), sorted(self.fixes, key=lambda x: x[0])


def autofix(code, lang):
    """Return (fixed_code, [(line_number, message), ...])."""
    if lang == "auto":
        from .api import detect_language
        lang = detect_language(code)
    fixed, fixes = Fixer(code, lang).run()
    return fixed, fixes
