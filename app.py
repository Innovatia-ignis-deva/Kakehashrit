"""Kakehashira - Python / C++ / JavaScript converter, auto-fixer and command reference.

Run:  streamlit run app.py
Made by Devashrit Panda
"""
import streamlit as st
import streamlit.components.v1 as components

from engine import LANGUAGES, autofix, convert, detect_language
from engine.commands_data import COMMANDS
from engine.examples import EXAMPLES
from ui import AUTHOR, CSS, code_block, commands_html, copy_button_html, footer_html, hero_html, rows_html

st.set_page_config(page_title="Kakehashira 架け橋 | Code Converter", page_icon="⚡", layout="wide", initial_sidebar_state="collapsed")
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(hero_html(), unsafe_allow_html=True)

SRC_OPTIONS = ["auto", "python", "cpp", "js"]
TGT_OPTIONS = ["python", "cpp", "js"]
NAMES = {"auto": "Auto-detect", **LANGUAGES}
EXT = {"python": "py", "cpp": "cpp", "js": "js"}

ss = st.session_state
ss.setdefault("src_lang", "python")
ss.setdefault("tgt_lang", "cpp")
ss.setdefault("src_code", EXAMPLES["Hello & loops"]["python"])
ss.setdefault("result", None)
ss.setdefault("fix_first", True)
ss.setdefault("ex_pick", "-")
ss.setdefault("fx_lang", "auto")
ss.setdefault("fx_code", "")
ss.setdefault("fx_result", None)


# ------------------------------------------------------------------ callbacks
def run_convert():
    code = ss.src_code
    if not code.strip():
        ss.result = None
        return
    ss.result = convert(code, ss.src_lang, ss.tgt_lang, fix_first=ss.fix_first)


def load_example():
    name = ss.ex_pick
    if name != "-":
        lang = "python" if ss.src_lang == "auto" else ss.src_lang
        ss.src_code = EXAMPLES[name][lang]
        ss.result = None
    ss.ex_pick = "-"


def swap_languages():
    res = ss.result
    old_src = res["src"] if res else (detect_language(ss.src_code) if ss.src_lang == "auto" else ss.src_lang)
    new_code = res["code"] if res else ss.src_code
    ss.src_lang, ss.tgt_lang = ss.tgt_lang, old_src
    ss.src_code = new_code
    run_convert()


def run_fix():
    if ss.fx_code.strip():
        lang = detect_language(ss.fx_code) if ss.fx_lang == "auto" else ss.fx_lang
        fixed, fixes = autofix(ss.fx_code, lang)
        ss.fx_result = {"code": fixed, "fixes": fixes, "lang": lang}
    else:
        ss.fx_result = None


def send_fixed_to_converter():
    if ss.fx_result:
        ss.src_code = ss.fx_result["code"]
        ss.src_lang = ss.fx_result["lang"]
        ss.result = None


tab_convert, tab_fix, tab_ref, tab_about = st.tabs(["⚡  Convert", "🛠  Auto-Fix", "📚  Command Reference", "ℹ️  About"])

# ================================================================== CONVERT
with tab_convert:
    left, mid, right = st.columns([10, 1.6, 10], gap="medium")
    with left:
        st.markdown('<div class="glass pane"><div class="label">Source</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1])
        c1.selectbox("From", SRC_OPTIONS, key="src_lang", format_func=NAMES.get)
        c2.selectbox("Load an example", ["-"] + list(EXAMPLES), key="ex_pick", on_change=load_example)
        st.text_area("Your code", key="src_code", height=400, label_visibility="collapsed", placeholder="Paste or type code here...")
        st.markdown("</div>", unsafe_allow_html=True)
    with mid:
        st.markdown("<div style='height:150px'></div>", unsafe_allow_html=True)
        st.button("⇄", on_click=swap_languages, help="Swap languages (moves the output into the input)")
    with right:
        st.markdown('<div class="glass pane"><div class="label">Result</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([1, 1])
        c1.selectbox("To", TGT_OPTIONS, key="tgt_lang", format_func=NAMES.get)
        c2.checkbox("Auto-fix syntax errors first", key="fix_first", help="Repairs typos, missing colons/semicolons, swapped commas, unbalanced brackets before converting.")
        res = ss.result
        st.markdown(code_block(res["code"] if res else "", ss.tgt_lang), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    b1, b2, b3 = st.columns([2, 1, 1])
    b1.button("⚡  Convert", on_click=run_convert, key="convert_btn")
    if ss.result:
        res = ss.result
        with b2:
            components.html(copy_button_html(res["code"]), height=48)
        b3.download_button("⬇  Download", res["code"], file_name="converted." + EXT[ss.tgt_lang], mime="text/plain", key="dl_conv")
        if res["src"] != ss.src_lang or ss.src_lang == "auto":
            st.markdown(rows_html([("Detected", "Source looks like %s." % NAMES[res["src"]])], "ok"), unsafe_allow_html=True)
        if res["fixes"]:
            with st.expander("🛠  %d syntax fix(es) applied before converting" % len(res["fixes"])):
                st.markdown(rows_html([("Line %d" % a, b) for a, b in res["fixes"]]), unsafe_allow_html=True)
                st.text_area("Corrected source", res["source_code"], height=200, key="fixed_src_view")
        if res["warnings"]:
            st.markdown(rows_html([("Note", w) for w in res["warnings"]], "warn"), unsafe_allow_html=True)

# ================================================================== AUTO-FIX
with tab_fix:
    st.markdown('<div class="glass pane"><div class="label">Auto-correct silly syntax errors</div>'
                '<span style="color:#9db2cf">Fixes spelling of keywords (<code>prnt</code>, <code>retrun</code>, <code>consol.log</code>), '
                'missing colons / semicolons, <code>;</code> typed instead of <code>,</code> (and vice versa), <code>=</code> instead of <code>==</code>, '
                'missing or extra brackets / braces / quotes, missing list commas, missing <code>#include</code>s and more.</span></div>',
                unsafe_allow_html=True)
    st.write("")
    fl, fr = st.columns(2, gap="medium")
    with fl:
        st.selectbox("Language of the code", SRC_OPTIONS, key="fx_lang", format_func=NAMES.get)
        st.text_area("Broken code", key="fx_code", height=380, label_visibility="collapsed",
                     placeholder="Paste code with mistakes here...\n\ndef add(a, b)\n    retrun a + b;")
        st.button("🛠  Fix my code", on_click=run_fix, key="fix_btn")
    with fr:
        fx = ss.fx_result
        st.markdown('<div class="label" style="margin-top:6px">Corrected code</div>', unsafe_allow_html=True)
        st.markdown(code_block(fx["code"] if fx else "", fx["lang"] if fx else "python"), unsafe_allow_html=True)
        if fx:
            d1, d2, d3 = st.columns(3)
            with d1:
                components.html(copy_button_html(fx["code"]), height=48)
            d2.download_button("⬇  Download", fx["code"], file_name="fixed." + EXT[fx["lang"]], mime="text/plain", key="dl_fix")
            d3.button("➜  To converter", on_click=send_fixed_to_converter, key="send_btn")
    if ss.fx_result:
        fx = ss.fx_result
        if fx["fixes"]:
            st.markdown('<div class="label" style="margin-top:18px">%d fix(es) applied</div>' % len(fx["fixes"]), unsafe_allow_html=True)
            st.markdown(rows_html([("Line %d" % a, b) for a, b in fx["fixes"]]), unsafe_allow_html=True)
        else:
            st.markdown(rows_html([("All good", "No syntax slips found - nothing to fix.")], "ok"), unsafe_allow_html=True)

# ================================================================== REFERENCE
with tab_ref:
    top1, top2 = st.columns([1, 2])
    lang_pick = top1.radio("Language", ["python", "cpp", "js"], horizontal=True, format_func=NAMES.get, key="ref_lang")
    query = top2.text_input("Search commands", key="ref_query", placeholder="e.g. loop, sort, string, vector, print ...")
    rows = COMMANDS[lang_pick]
    cats = list(dict.fromkeys(r["category"] for r in rows))
    picked = st.multiselect("Filter by category", cats, key="ref_cats_" + lang_pick)
    table, count = commands_html(rows, query, picked)
    st.markdown('<div class="label" style="margin-top:6px">%d command(s) - %s</div>' % (count, NAMES[lang_pick]), unsafe_allow_html=True)
    st.markdown(table, unsafe_allow_html=True)

# ================================================================== ABOUT
with tab_about:
    st.markdown(f"""
<div class="glass pane" style="padding:26px 30px">
<h3 style="margin-top:0">How it works</h3>
<p style="color:#c7d6ec">Kakehashira parses your program into a small language-neutral tree (variables, loops, conditions, functions, lists, input/output),
then writes that tree out in the target language. That gives all six directions - Python, C++ and JavaScript, each to each other - from one engine.</p>
<h4>Supported</h4>
<ul style="color:#c7d6ec">
<li>Variables, arithmetic, comparisons, <code>and/or/not</code> &harr; <code>&amp;&amp;/||/!</code>, ternaries, f-strings &harr; template literals</li>
<li><code>if / elif / else</code>, <code>while</code>, <code>for</code> (counted loops &harr; <code>range()</code>, for-each), <code>break</code>, <code>continue</code></li>
<li>Functions with defaults and recursion, <code>return</code>, lists / vectors / arrays and <code>append</code> &harr; <code>push_back</code> &harr; <code>push</code></li>
<li><code>print</code> &harr; <code>cout</code> &harr; <code>console.log</code>, and <code>input</code> &harr; <code>cin/getline</code> &harr; <code>prompt</code></li>
<li>Common math (<code>sqrt, pow, floor, abs, min, max</code>) and string helpers</li>
</ul>
<h4>Good to know</h4>
<ul style="color:#c7d6ec">
<li>Classes, templates, pointers, dictionaries/maps, exceptions and other advanced features are not translated - they are kept as clearly marked comments so you can finish them by hand.</li>
<li>C++ is statically typed, so types are inferred from values. Generated functions use <code>auto</code> parameters: compile with <code>g++ -std=c++20</code>.</li>
<li>Always review generated code - this is a learning and productivity tool, not a certified compiler.</li>
</ul>
<p style="margin-bottom:0;color:#9db2cf">Made by <b>{AUTHOR}</b></p>
</div>""", unsafe_allow_html=True)

st.markdown(footer_html(), unsafe_allow_html=True)
