<h1 align="center">😎😎 Kakehashrit 架け橋リット</h1>
<p align="center"><i>Kakehashi means "bridge" in Japanese.</i><br><b>Python ⇄ C++ ⇄ JavaScript</b> converter, syntax auto-fixer and command reference<br>in a glassy Streamlit website.</p>
<p align="center">Made by <b>Devashrit Panda</b></p>

## Features
- **Convert in all 6 directions** between Python, C++ and JavaScript (with auto language detection).
- **Auto-fix silly syntax errors**: typos, missing colons/semicolons, swapped `,` and `;`, `=` vs `==`, unbalanced brackets, quotes, missing includes.
- **Command reference**: 80 Python, 79 C++ and 62 JavaScript commands, searchable.
- Glass-morphism dark UI, syntax highlighting, copy and download buttons.
- Tested by compiling/running converted programs with `g++` and `node`.

## Quick start
```bash
pip install -r requirements.txt
streamlit run app.py
```
Full instructions (GitHub, deployment, Docker): see [RUN_GUIDE.md](RUN_GUIDE.md) (simple steps) and [GITHUB_PAGE.md](GITHUB_PAGE.md) (repo description kit). Old link:(RUN_GUIDE.md).

## How it works
Source → parser → language-neutral tree → emitter → target. See `engine/`.

## Limitations
Classes, templates, pointers, maps/dicts and exceptions are not translated (kept as comments).
C++ output uses `auto` parameters, so compile with `-std=c++20`. Review generated code before use.

## License
MIT © Devashrit Panda
