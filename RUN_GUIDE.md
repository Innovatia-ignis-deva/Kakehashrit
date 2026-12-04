# 架け橋 Kakehashira - Super Simple Guide

Made by **Devashrit Panda**

> **Kakehashira (架け橋)** is a Japanese word that means **"bridge"**.
> This project is a bridge between **Python**, **C++** and **JavaScript**.

This guide is written in simple words. Follow the steps **in order**. Do not skip any sub-step.

---

## PART 1 - Run the website on your computer

### Step 1: Check that Python is installed
1. Open a terminal:
   - **Windows:** press the `Windows` key, type `cmd`, press `Enter`.
   - **Mac:** press `Cmd + Space`, type `Terminal`, press `Enter`.
   - **Linux:** press `Ctrl + Alt + T`.
2. Type this and press `Enter`:
   ```
   python --version
   ```
3. Look at the answer:
   - If you see `Python 3.9` or higher (like `3.11`, `3.12`) -> **good, go to Step 2**.
   - If you see "not found" -> on Mac/Linux try `python3 --version`.
   - Still not found -> install Python:
     1. Open **python.org/downloads**.
     2. Click the big yellow **Download** button.
     3. Run the file you downloaded.
     4. **Windows only:** on the first screen tick the box **"Add python.exe to PATH"**.
     5. Click **Install Now**, wait, click **Close**.
     6. Close the terminal, open it again, and repeat sub-steps 2 and 3.

### Step 2: Unzip the project
1. Find `kakehashira.zip` (probably in your **Downloads** folder).
2. **Windows:** right-click it -> **Extract All...** -> **Extract**.
   **Mac:** double-click it.
3. You now have a folder called `kakehashira`. Move it to your **Desktop** so it is easy to find.

### Step 3: Open the terminal inside the folder
1. In the terminal type `cd ` (the letters c, d, then **one space**).
2. Now type the folder place:
   - **Windows:** `cd Desktop\kakehashira`
   - **Mac/Linux:** `cd ~/Desktop/kakehashira`
3. Press `Enter`.
4. Check you are in the right place. Type:
   - **Windows:** `dir`
   - **Mac/Linux:** `ls`
5. You must see the files `app.py` and `requirements.txt` in the list. If not, you are in the wrong folder - redo sub-steps 1 to 3.

### Step 4: Make a clean room for the project (virtual environment)
*(This keeps the project's tools separate from the rest of your computer. It is optional but recommended.)*
1. Type and press `Enter`:
   ```
   python -m venv .venv
   ```
   (Mac/Linux: use `python3` if `python` did not work.)
2. Wait about 10-20 seconds. Nothing is printed when it finishes - that is normal.
3. Switch it on:
   - **Windows:** `.venv\Scripts\activate`
   - **Mac/Linux:** `source .venv/bin/activate`
4. You should now see `(.venv)` at the start of the terminal line. That means it is on.

> **Windows error "running scripts is disabled"?** Type
> `Set-ExecutionPolicy -Scope Process Bypass` and press Enter, then try sub-step 3 again.
> (Or open **Command Prompt (cmd)** instead of PowerShell.)

### Step 5: Install the one tool the website needs
1. Type and press `Enter`:
   ```
   pip install -r requirements.txt
   ```
2. Wait 1-3 minutes. Lots of text scrolls by - that is normal.
3. When it stops and you can type again, look for the words `Successfully installed`. Done.

### Step 6: Start the website
1. Type and press `Enter`:
   ```
   streamlit run app.py
   ```
2. If it asks for an email, just press `Enter` (you can skip it).
3. Your browser opens by itself at **http://localhost:8501**.
   If it does not, open your browser and type `localhost:8501` in the address bar yourself.
4. You should see the glass-style Kakehashira page. 🎉

### Step 7: Stop the website
1. Go back to the terminal window.
2. Press `Ctrl + C`.
3. Close the browser tab.

### Step 8: Run it again another day
1. Open the terminal and go to the folder (Step 3).
2. Switch on the clean room (Step 4, sub-step 3 only).
3. Run `streamlit run app.py` (Step 6).
*(You do NOT need to install again.)*

---

## PART 2 - How to use the website

### A) Convert code (first tab: ⚡ Convert)
1. Left box **From**: choose the language of your code (or **Auto-detect**).
2. Right box **To**: choose the language you want.
3. Paste your code in the big left box.
   *(No code? Use **Load an example** and pick one.)*
4. Click **⚡ Convert**.
5. Your new code appears on the right.
6. Click **Copy code** to copy it, or **Download** to save it as a file.
7. Click **⇄** to swap sides and convert back the other way.

### B) Fix mistakes (second tab: 🛠 Auto-Fix)
1. Choose the language of your broken code.
2. Paste the broken code in the left box.
3. Click **🛠 Fix my code**.
4. The right side shows the corrected code.
5. Under it you see a list: "Line 3: Added the missing ':'" and so on. Read it to learn what was wrong.
6. Click **To converter** to send the fixed code to the Convert tab.

**Shortcut:** on the Convert tab keep the box **"Auto-fix syntax errors first"** ticked. It fixes and converts in one click.

### C) Look up commands (third tab: 📚 Command Reference)
1. Pick **Python**, **C++** or **JavaScript**.
2. Type a word in the search box (for example `loop`, `sort`, `print`).
3. Optional: choose a category like *Strings* or *Lists* to narrow it down.
4. Each row shows: command, syntax, what it does, and an example.

---

## PART 3 - Put it on GitHub (no Git knowledge needed)

### Step 1: Make a GitHub account
1. Go to **github.com** -> **Sign up**. Follow the screens. (Skip if you already have one.)

### Step 2: Create the repository (the project page)
1. Click the **+** at the top right -> **New repository**.
2. **Repository name:** type `kakehashira`
3. **Description:** copy it from the file **`GITHUB_PAGE.md`** (section 2).
4. Choose **Public**.
5. **Do NOT tick** "Add a README" (the project already has one).
6. Click **Create repository**.

### Step 3: Upload the files
1. On the new empty page click the link **"uploading an existing file"**.
2. Open your unzipped `kakehashira` folder on your computer.
3. Press `Ctrl + A` (Mac: `Cmd + A`) to select everything **inside** the folder.
4. Drag all of it into the GitHub page.
5. Wait for the upload bars to finish.
6. In the box "Commit changes" type: `Add Kakehashira project`
7. Click **Commit changes**.

> **Folders missing?** Some browsers skip folders that start with a dot (`.github`, `.streamlit`).
> The website needs `.streamlit/config.toml` for its colours. If they are missing, use the Git method below.

### Step 3 (alternative): Upload with Git commands
1. Install Git from **git-scm.com** (click Next on everything).
2. In the terminal, inside the `kakehashira` folder, type these **one by one**:
   ```
   git init
   git add .
   git commit -m "Add Kakehashira project"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/kakehashira.git
   git push -u origin main
   ```
3. Replace `YOUR-USERNAME` with your GitHub name.
4. If it asks you to log in, follow the pop-up.

### Step 4: Fill in the repository page
1. Open **`GITHUB_PAGE.md`** and follow sections 2, 3 and 4 (About text, topics, social preview).
2. Refresh your repository page. It now looks complete.

---

## PART 4 - Put the website online for free (optional)

1. Go to **share.streamlit.io** and click **Continue with GitHub**.
2. Click **Create app** -> **Deploy a public app from GitHub**.
3. **Repository:** choose `kakehashira`. **Branch:** `main`. **Main file path:** `app.py`.
4. Click **Deploy**. Wait 2-5 minutes.
5. You get a link like `https://your-name-kakehashira.streamlit.app`.
6. Copy that link and paste it into the **Website** box of your GitHub repository (click the ⚙ next to "About").

---

## Something went wrong? (Quick fixes)

| What you see | What to do |
|---|---|
| `python is not recognized` / `command not found` | Python is not installed or not in PATH. Redo Part 1 Step 1 (tick "Add to PATH"). Mac/Linux: use `python3`. |
| `pip is not recognized` | Use `python -m pip install -r requirements.txt` |
| `streamlit is not recognized` | Use `python -m streamlit run app.py` |
| `No such file or directory: app.py` | You are in the wrong folder. Redo Step 3 and check with `dir` / `ls`. |
| `Port 8501 is already in use` | Use `streamlit run app.py --server.port 8600` and open `localhost:8600` |
| Page looks plain / not glassy | Press `Ctrl + Shift + R` to hard-refresh. Use an up-to-date Chrome, Edge, Firefox or Safari. |
| Browser did not open | Type `localhost:8501` into the address bar. |

---

## Optional: run the tests
```
pip install -r requirements-dev.txt
python -m pytest -q
```
If you see `passed`, everything works.
