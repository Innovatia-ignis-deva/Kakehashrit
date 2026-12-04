"""UI helpers for the Kakehashira Streamlit app (pure Python, no Streamlit import -> easy to test)."""
import html
import keyword
import re

AUTHOR = "Devashrit Panda"

# Palette: cyan / teal / sky / amber on deep navy glass. (No purple anywhere.)
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+JP:wght@500;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root{
  --bg:#07101e; --text:#e8f1ff; --muted:#9db2cf; --line:rgba(255,255,255,.14);
  --cyan:#22d3ee; --teal:#2dd4bf; --sky:#38bdf8; --amber:#fbbf24; --mint:#34d399;
  --glass:rgba(255,255,255,.065); --glass-strong:rgba(255,255,255,.10);
}
html, body, [data-testid="stAppViewContainer"], .stApp { font-family:'Inter',system-ui,sans-serif; color:var(--text); }

/* ---------- background: deep navy + drifting colour glows ---------- */
.stApp{
  background:
    radial-gradient(1200px 700px at 8% -10%, rgba(34,211,238,.20), transparent 60%),
    radial-gradient(900px 600px at 105% 10%, rgba(45,212,191,.16), transparent 60%),
    radial-gradient(900px 700px at 50% 115%, rgba(56,189,248,.16), transparent 60%),
    linear-gradient(160deg,#06101d 0%,#0a1a2e 55%,#07131f 100%);
  background-attachment:fixed;
}
.stApp::before, .stApp::after{
  content:""; position:fixed; z-index:0; border-radius:50%; filter:blur(90px); opacity:.55; pointer-events:none;
  animation:drift 22s ease-in-out infinite alternate;
}
.stApp::before{ width:420px; height:420px; left:-80px; top:35%; background:radial-gradient(circle,#fbbf24 0%,transparent 70%); opacity:.16; }
.stApp::after { width:520px; height:520px; right:-120px; bottom:-60px; background:radial-gradient(circle,#22d3ee 0%,transparent 70%); animation-duration:28s; opacity:.22;}
@keyframes drift{ from{transform:translate(0,0) scale(1);} to{transform:translate(60px,-40px) scale(1.15);} }

[data-testid="stHeader"]{ background:transparent; }
[data-testid="stDeployButton"], #MainMenu, footer{ display:none !important; visibility:hidden; }
.block-container{ position:relative; z-index:1; max-width:1280px; padding-top:1.6rem; padding-bottom:5.5rem; }

/* ---------- glass primitives ---------- */
.glass{
  background:var(--glass);
  border:1px solid var(--line);
  border-radius:22px;
  backdrop-filter:blur(20px) saturate(150%);
  -webkit-backdrop-filter:blur(20px) saturate(150%);
  box-shadow:0 10px 40px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.18);
}
.hero{ padding:30px 34px; margin-bottom:18px; position:relative; overflow:hidden; }
.hero::after{ content:""; position:absolute; inset:-1px; border-radius:22px; pointer-events:none;
  background:linear-gradient(120deg,rgba(255,255,255,.14),transparent 30%,transparent 70%,rgba(34,211,238,.18)); }
.hero h1{ margin:0; font-size:2.75rem; font-weight:800; letter-spacing:-.03em; line-height:1.1;
  background:linear-gradient(90deg,#67e8f9 0%,#5eead4 45%,#fde68a 100%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.hero h1 .jp{ font-family:'Noto Sans JP','Inter',sans-serif; font-size:.5em; margin-left:.55em; font-weight:700; color:#fde68a; -webkit-text-fill-color:#fde68a; letter-spacing:.05em; }
.hero p{ margin:.55rem 0 0; color:var(--muted); font-size:1.05rem; max-width:760px; }
.chips{ display:flex; gap:9px; flex-wrap:wrap; margin-top:18px; }
.chip{ padding:6px 14px; border-radius:999px; font-size:.82rem; font-weight:600; border:1px solid var(--line); background:var(--glass-strong); color:var(--text); }
.chip.py{ border-color:rgba(251,191,36,.55); color:#fde68a; }
.chip.cpp{ border-color:rgba(56,189,248,.55); color:#bae6fd; }
.chip.js{ border-color:rgba(52,211,153,.55); color:#a7f3d0; }
.chip.by{ border-color:rgba(34,211,238,.6); color:#a5f3fc; }
.label{ font-size:.78rem; text-transform:uppercase; letter-spacing:.12em; color:var(--muted); font-weight:700; margin:2px 0 8px 2px; }
.pane{ padding:16px 18px 10px; }

/* ---------- code output ---------- */
.code-out{
  font-family:'JetBrains Mono',ui-monospace,monospace; font-size:.88rem; line-height:1.6;
  background:rgba(4,12,24,.62); border:1px solid var(--line); border-radius:16px;
  padding:16px 18px; margin:0; overflow:auto; max-height:520px; min-height:300px; white-space:pre; color:#dbeafe;
  box-shadow:inset 0 2px 14px rgba(0,0,0,.35);
}
.code-out .k{color:#67e8f9;font-weight:600} .code-out .s{color:#fcd34d} .code-out .n{color:#7dd3fc}
.code-out .c{color:#6f90b3;font-style:italic} .code-out .p{color:#5eead4}
.empty{ color:var(--muted); font-style:italic; }

/* ---------- Streamlit widgets ---------- */
.stTextArea textarea, .stTextInput input{
  font-family:'JetBrains Mono',ui-monospace,monospace !important; font-size:.88rem !important; color:#e8f1ff !important;
  background:rgba(4,12,24,.62) !important; border:1px solid var(--line) !important; border-radius:16px !important;
  box-shadow:inset 0 2px 14px rgba(0,0,0,.35);
}
.stTextArea textarea:focus, .stTextInput input:focus{ border-color:var(--cyan) !important; box-shadow:0 0 0 3px rgba(34,211,238,.22) !important; }
.stTextInput input{ font-family:'Inter',sans-serif !important; }
div[data-baseweb="select"] > div{ background:var(--glass-strong) !important; border:1px solid var(--line) !important; border-radius:14px !important; color:var(--text) !important; }
div[data-baseweb="popover"] ul{ background:#0c1a2e !important; border:1px solid var(--line); border-radius:12px; }
label, .stMarkdown, [data-testid="stWidgetLabel"] p{ color:var(--text); }
[data-testid="stWidgetLabel"] p{ font-weight:600; font-size:.88rem; color:var(--muted); }

.stButton > button, .stDownloadButton > button{
  width:100%; border:1px solid rgba(255,255,255,.28); border-radius:14px; padding:.62rem 1rem; font-weight:700; letter-spacing:.01em;
  color:#04202b; background:linear-gradient(135deg,#67e8f9 0%,#2dd4bf 55%,#7dd3fc 100%);
  box-shadow:0 8px 24px rgba(34,211,238,.28), inset 0 1px 0 rgba(255,255,255,.55); transition:transform .15s ease, box-shadow .15s ease, filter .15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover{ transform:translateY(-2px); filter:brightness(1.07); box-shadow:0 12px 30px rgba(34,211,238,.4); color:#04202b; border-color:rgba(255,255,255,.5); }
.stButton > button:active, .stDownloadButton > button:active{ transform:translateY(0); }
.stButton > button:focus:not(:active){ border-color:rgba(255,255,255,.6); color:#04202b; }
.stButton > button p, .stDownloadButton > button p{ color:#04202b !important; font-weight:700; }

/* tabs */
div[data-baseweb="tab-list"]{ gap:6px; padding:6px; background:var(--glass); border:1px solid var(--line); border-radius:18px; backdrop-filter:blur(16px); width:fit-content; }
button[data-baseweb="tab"]{ border-radius:13px !important; padding:8px 18px !important; color:var(--muted) !important; background:transparent !important; font-weight:600; }
button[data-baseweb="tab"][aria-selected="true"]{ color:#04202b !important; background:linear-gradient(135deg,#67e8f9,#5eead4) !important; box-shadow:0 6px 18px rgba(34,211,238,.3); }
button[data-baseweb="tab"][aria-selected="true"] p{ color:#04202b !important; }
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"]{ display:none !important; }

[data-testid="stExpander"]{ background:var(--glass); border:1px solid var(--line) !important; border-radius:16px !important; }
[data-testid="stAlert"]{ border-radius:14px; background:var(--glass-strong); border:1px solid var(--line); }
[data-testid="stCheckbox"] label span{ color:var(--text); }
::selection{ background:rgba(34,211,238,.35); }
::-webkit-scrollbar{ width:10px; height:10px; } ::-webkit-scrollbar-thumb{ background:rgba(255,255,255,.22); border-radius:10px; } ::-webkit-scrollbar-track{ background:transparent; }

/* ---------- note / fix list ---------- */
.fixlist{ display:flex; flex-direction:column; gap:7px; margin-top:8px; }
.fixrow{ display:flex; gap:12px; align-items:flex-start; padding:9px 14px; border-radius:12px; background:var(--glass); border:1px solid var(--line); font-size:.9rem; }
.fixrow b{ color:var(--cyan); min-width:58px; font-family:'JetBrains Mono',monospace; font-weight:600; }
.warnrow{ border-color:rgba(251,191,36,.45); } .warnrow b{ color:var(--amber); }
.okrow{ border-color:rgba(52,211,153,.5); } .okrow b{ color:var(--mint); }

/* ---------- command reference ---------- */
.cmd-wrap{ padding:6px 8px 12px; overflow-x:auto; }
.cmd-cat{ margin:18px 12px 8px; font-weight:800; letter-spacing:.02em; color:#a5f3fc; font-size:1.02rem; display:flex; align-items:center; gap:10px; }
.cmd-cat::after{ content:""; flex:1; height:1px; background:linear-gradient(90deg,var(--line),transparent); }
table.cmd{ width:100%; border-collapse:separate; border-spacing:0 6px; font-size:.88rem; }
table.cmd th{ text-align:left; color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:.1em; padding:2px 12px; }
table.cmd td{ padding:10px 12px; vertical-align:top; background:rgba(255,255,255,.045); border-top:1px solid rgba(255,255,255,.08); border-bottom:1px solid rgba(255,255,255,.08); }
table.cmd td:first-child{ border-left:1px solid rgba(255,255,255,.08); border-radius:12px 0 0 12px; font-weight:700; color:#e8f1ff; white-space:nowrap; }
table.cmd td:last-child{ border-right:1px solid rgba(255,255,255,.08); border-radius:0 12px 12px 0; }
table.cmd tr:hover td{ background:rgba(34,211,238,.09); }
table.cmd code{ font-family:'JetBrains Mono',monospace; font-size:.82rem; color:#99f6e4; background:rgba(4,12,24,.55); padding:2px 7px; border-radius:7px; white-space:pre-wrap; }
table.cmd td.desc{ color:#c7d6ec; }

/* ---------- footer ---------- */
.footer{ position:fixed; left:50%; bottom:14px; transform:translateX(-50%); z-index:50; padding:9px 22px; border-radius:999px; font-size:.86rem; color:var(--muted); white-space:nowrap; }
.footer b{ background:linear-gradient(90deg,#67e8f9,#fde68a); -webkit-background-clip:text; background-clip:text; color:transparent; font-weight:800; }
@media (max-width:760px){ .hero h1{font-size:2rem;} .hero{padding:22px;} .footer{font-size:.74rem; padding:8px 14px;} }
</style>
"""


def hero_html():
    return f"""
<div class="glass hero">
  <h1>Kakehashira<span class="jp">架け橋</span></h1>
  <p>The <i>code bridge</i> (架け橋, <i>kakehashira</i> means &ldquo;bridge&rdquo;). One engine to convert between <b>Python</b>, <b>C++</b> and <b>JavaScript</b> in any direction,
  automatically repair silly syntax slips, and look up every common command - all in one place.</p>
  <div class="chips">
    <span class="chip py">Python</span><span class="chip cpp">C++</span><span class="chip js">JavaScript</span>
    <span class="chip">Auto-fix syntax</span><span class="chip">Command reference</span>
    <span class="chip by">Made by {AUTHOR}</span>
  </div>
</div>"""


def footer_html():
    return f'<div class="glass footer">Made by <b>{AUTHOR}</b> &nbsp;|&nbsp; Kakehashira v1.0</div>'


# ---------------------------------------------------------------- syntax highlighting
_KW = {
    "python": set(keyword.kwlist) | {"print", "input", "len", "range", "int", "float", "str", "list", "dict", "self"},
    "cpp": set("""int double float char bool void string auto const static return if else while for do break continue class struct public
        private switch case default new delete true false nullptr using namespace include cout cin endl vector map set size_t long short
        unsigned try catch throw template typename""".split()),
    "js": set("""function return if else while for do break continue let const var class new this true false null undefined typeof
        switch case default try catch throw async await import export from of in console""".split()),
}
_COMMENT = {"python": r"#[^\n]*", "cpp": r"//[^\n]*", "js": r"//[^\n]*"}


def highlight(code, lang):
    lang = lang if lang in _KW else "python"
    pre = r"|(?P<p>^[ \t]*#[ \t]*\w+[^\n]*)" if lang == "cpp" else ""
    pat = re.compile(
        r"(?P<c>%s)%s|(?P<s>f?\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|(?P<n>\b\d+(?:\.\d+)?\b)|(?P<k>\b(?:%s)\b)"
        % (_COMMENT[lang], pre, "|".join(sorted(_KW[lang]))), re.M)
    out, last = [], 0
    for m in pat.finditer(code):
        out.append(html.escape(code[last:m.start()]))
        out.append('<span class="%s">%s</span>' % (m.lastgroup, html.escape(m.group(0))))
        last = m.end()
    out.append(html.escape(code[last:]))
    return "".join(out)


def code_block(code, lang):
    if not code.strip():
        return '<pre class="code-out"><span class="empty">The converted code will appear here...</span></pre>'
    return '<pre class="code-out">%s</pre>' % highlight(code, lang)


def rows_html(items, kind="fix"):
    """items: list of (label, text)"""
    cls = {"fix": "fixrow", "warn": "fixrow warnrow", "ok": "fixrow okrow"}[kind]
    rows = "".join('<div class="%s"><b>%s</b><span>%s</span></div>' % (cls, html.escape(str(a)), html.escape(str(b))) for a, b in items)
    return '<div class="fixlist">%s</div>' % rows


# ---------------------------------------------------------------- command reference
def commands_html(rows, query="", categories=None):
    q = query.strip().lower()
    shown = [r for r in rows if (not categories or r["category"] in categories) and
             (not q or q in (r["command"] + " " + r["syntax"] + " " + r["description"] + " " + r["example"] + " " + r["category"]).lower())]
    if not shown:
        return '<div class="glass pane"><span class="empty">No commands match your search.</span></div>', 0
    parts, cat = ['<div class="glass cmd-wrap">'], None
    for r in shown:
        if r["category"] != cat:
            if cat is not None:
                parts.append("</tbody></table>")
            cat = r["category"]
            parts.append('<div class="cmd-cat">%s</div><table class="cmd"><thead><tr><th>Command</th><th>Syntax</th><th>What it does</th><th>Example</th></tr></thead><tbody>' % html.escape(cat))
        parts.append("<tr><td>%s</td><td><code>%s</code></td><td class='desc'>%s</td><td><code>%s</code></td></tr>" % (
            html.escape(r["command"]), html.escape(r["syntax"]), html.escape(r["description"]), html.escape(r["example"])))
    parts.append("</tbody></table></div>")
    return "".join(parts), len(shown)


def copy_button_html(text, label="Copy code"):
    """Self-contained snippet for st.components.v1.html (clipboard with fallback)."""
    import json
    payload = json.dumps(text).replace("</", "<\\/")
    return """
<style>
 body{margin:0;font-family:Inter,system-ui,sans-serif}
 button{width:100%;padding:11px 14px;border-radius:14px;border:1px solid rgba(255,255,255,.3);cursor:pointer;font-weight:700;font-size:14px;
  color:#e8f1ff;background:rgba(255,255,255,.09);backdrop-filter:blur(10px);transition:all .15s}
 button:hover{background:rgba(34,211,238,.22);border-color:#22d3ee}
</style>
<button id="b">%s</button>
<script>
 const t=%s, b=document.getElementById('b');
 b.onclick=async()=>{
   try{ await navigator.clipboard.writeText(t); }
   catch(e){ const a=document.createElement('textarea'); a.value=t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); }
   b.textContent='Copied!'; setTimeout(()=>b.textContent=%s,1400);
 };
</script>""" % (html.escape(label), payload, json.dumps(label))
