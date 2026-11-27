# Setup: requirements on any OS

Read at the start of every use (SKILL.md, "Getting started"). The skill works on Windows, macOS and Linux; everything OS-specific is here or in `scripts/check_setup.py` and `scripts/files.py`.

Contents: 1) What's needed · 2) Running the check · 3) If something is missing · 4) Email to IT · 5) Commands by OS · 6) Fewer permission prompts

## 1. What's needed

| Item | Required? | For | Admin rights to install? |
|---|---|---|---|
| Claude with skills enabled | Yes | Running the skill | — (already there if the skill is running) |
| A browser Claude can drive: the Browser pane of the Claude desktop app, or Google Chrome + the "Claude in Chrome" extension | No: without it the skill works in manual mode (SKILL.md, "If no browser is available") | Filling Concur | Chrome: usually yes. The extension: no (Chrome Web Store), unless IT blocks extensions |
| Python 3.8+ | Yes, for the expense sheet and the helper scripts | `scripts/*.py` | Usually yes |
| `openpyxl` | Yes | Excel expense sheet | No (installed in the user's own folder) |
| `reportlab` | No | PDF of the sheet (otherwise export it from Excel) | No |
| `pillow` | No | Smaller copies of receipt photos (fewer credits) | No |
| `pypdf` | No | Reading PDF receipts as text (fewer credits); the `pdftotext` program also works | No |
| `git` | No | Installing/updating the skill with `git clone`/`git pull` | Usually yes |
| `gh` (GitHub CLI) | No | Sending field notes from the terminal; maintainers | Usually yes |

Whether a browser is connected is checked with the tools (`references/concur-browser.md` §1), not by the script.

## 2. Running the check

1. **Find Python.** macOS/Linux: `python3 --version`. Windows: `py -3 --version`; if that fails, `python --version`. On Windows, a message about the Microsoft Store, "not recognized" or no output means Python is missing. On Windows, check first which shell runs your commands (Claude Code may use Git Bash or PowerShell): `echo $PSVersionTable` prints something only in PowerShell.
2. **Run the check** with that Python: `<python> "<skill folder>/scripts/check_setup.py"`. It prints JSON (see the script's header). It installs nothing.
3. Use **`python_for_scripts`** from the report for every script of the skill, and save it in the profile ("Python for the scripts"), together with the OS. It may be a different Python from the one that ran the check: if another Python on the computer already has the libraries, the check picks it (`python_note` says so) instead of asking to install them.
4. Use **`downloads_dir`** as the Downloads folder (on Windows it may be inside OneDrive).
5. If `update_available` is true, tell the person in one line, with how to update (README, "Install").
6. If `unsent_field_notes` lists files, the opening message asks to send them first (`references/learning.md` §2).
7. **In the Claude chat app** the skill runs in a sandbox: Python is already there, and a missing library can be installed with pip right there (no admin, no IT; it disappears when the conversation ends). The rest of this file is for skills installed on the person's computer.

If `ready` is true and nothing optional is missing that matters for this trip, say nothing about setup.

## 3. If something is missing

Tell the person, in plain words, what's missing and what it's for, and follow the first row that applies. Never install anything without their explicit yes, and never type a password: if the system asks for one (macOS dialog, `sudo`, Windows UAC prompt), the person enters it or approves it.

| Case | What to do |
|---|---|
| Only **Python libraries** are missing (`openpyxl`, `reportlab`, `pillow`) | They go into the person's own user folder and don't need admin rights. Offer to install them; on a yes, run the `install_commands` from the report, then run the check again. If pip fails (company proxy, blocked network), go to the IT email. |
| A **program** is missing (Python, Chrome, git, pip/venv on Linux) and `admin` is **true** | Offer to install it, saying what and from where (table in §5). On a yes, run the command; the person approves the system prompt. Commands with `sudo` are run by the person in their own terminal, because they ask for the password. Then run the check again. |
| A program is missing and `admin` is **false** | The person can't install programs on this computer: give them the email to IT (§4), ready to send. They send it from their own mailbox. |
| `admin` is **null** (couldn't tell) | Ask whether they can install software on this computer. Yes → row 2. No or not sure → row 3. |
| Any doubt about whether the Alliance allows it | Even with admin rights, a managed Alliance computer may require installing through IT. If the person isn't sure, use the email. |

While waiting for IT, continue with whatever doesn't need the missing item: without a browser, manual mode; without Python, read the receipts, classify them and fill Concur, and the person builds the expense sheet from their hub's template or later, once Python is installed.

## 4. Email to IT

Fill in the items from the check (`missing`, `os`, `os_version`) and leave the person's name and computer ID for them. Write it in English. Show it to the person (with a translation if they speak another language) and let them send it; the skill never sends emails.

> **To:** Alliance-ITsupport@cgiar.org
> **Subject:** Software installation request – Python for Concur expense reports
>
> Hello IT team,
>
> Could you please install the following on my computer? I use them to prepare my SAP Concur travel expense reports with Claude (the alliance-concur-travel skill).
>
> - <item 1, e.g. Python 3.12 (python.org / winget Python.Python.3.12)>
> - <item 2, e.g. Python libraries: openpyxl, reportlab, pillow>
>
> Computer: <OS and version>, <computer name or asset tag>
> I don't have administrator rights on this computer.
>
> Thank you,
> <name>

## 5. Commands by OS

**Installing programs** (only with the person's yes and admin rights; see §3):

| Program | Windows (PowerShell) | macOS | Linux |
|---|---|---|---|
| Python 3 | `winget install -e --id Python.Python.3.12` | With Homebrew (`brew --version` works): `brew install python`. Without it: `xcode-select --install` (Apple's command line tools, which include Python 3; it opens a dialog that asks for an administrator password) | `sudo apt install python3 python3-pip python3-venv` (Debian/Ubuntu) or `sudo dnf install python3 python3-pip` (Fedora) |
| Google Chrome | `winget install -e --id Google.Chrome` | `brew install --cask google-chrome`, or the installer from google.com/chrome (ask before downloading it) | Package from google.com/chrome (ask before downloading it) |
| git | `winget install -e --id Git.Git` | `xcode-select --install` or `brew install git` | `sudo apt install git` |
| GitHub CLI | `winget install -e --id GitHub.cli` | `brew install gh` | See cli.github.com |

After installing Python on Windows, open a new terminal so `py` / `python` are found, and run the check again.

**Everyday tasks:** prefer the scripts, which behave the same on every OS:

| Task | Command (`<python>` = `python_for_scripts`) |
|---|---|
| Real Downloads folder | `<python> scripts/files.py downloads` |
| Newest files in Downloads | `<python> scripts/files.py recent --n 20` |
| Copy receipts to the trip folder, renamed | `<python> scripts/files.py copy "<pattern>" "<trip folder>" --name "<new name>"` |
| Open a folder for the person | `<python> scripts/files.py open "<folder>"` |

If Python isn't available yet:

| Task | macOS / Linux (bash, zsh) | Windows (PowerShell) |
|---|---|---|
| Newest files in Downloads | `ls -lt ~/Downloads \| head -20` | `Get-ChildItem "$env:USERPROFILE\Downloads" \| Sort-Object LastWriteTime -Descending \| Select-Object -First 20` |
| Open a folder | `open "<folder>"` (macOS), `xdg-open "<folder>"` (Linux) | `explorer "<folder>"` |
| Temporary folder | `$TMPDIR` (macOS), `/tmp` (Linux) | `$env:TEMP` |
| Profile folder | `~/.claude/alliance-concur-travel/` | `$env:USERPROFILE\.claude\alliance-concur-travel\` |

Other differences to keep in mind:
- Keyboard: Cmd on macOS = Ctrl on Windows and Linux (select all, copy, paste).
- File manager: Finder (macOS), File Explorer (Windows), Files (Linux).
- Don't run Python with `-I`: it ignores libraries installed with `pip --user`.
- Always quote paths: folder names often have spaces.

## 6. Fewer permission prompts

Many "do you allow this?" prompts come from the app or the browser, not from the skill. The person can reduce them; **they change these settings themselves** (Claude never changes permission settings or clicks Allow for them). Suggest it in one line at the start; don't insist.

- **Claude in Chrome:** by default it asks before each action on a site. When it asks on `eu2.concursolutions.com`, choose **"Always allow actions on this site"**. Concur stops asking on every click; other sites keep asking; Chrome still asks before downloads and sensitive actions. Don't suggest "Skip all approvals": it applies to every site.
- **Claude's Browser pane** (desktop app): allow the Concur site when it asks.
- **Claude Code** (terminal): to stop being asked before each of the skill's scripts, the person can add rules to `~/.claude/settings.json` (all projects), under `permissions.allow`. Rules match the command text, and `*` matches anything. For example:

  ```json
  { "permissions": { "allow": [
      "Bash(*python* *alliance-concur-travel/scripts/*)",
      "Bash(py -3 *alliance-concur-travel/scripts/*)"
  ] } }
  ```

  The first rule covers `python3`, `python` or a full path to Python, with or without quotes; the second, the Windows launcher. These rules haven't been tried on every setup, so check them. Wildcard rules match by text, so keep them this narrow; don't allow all of Bash or all browser tools. To check what's active, type `/permissions` in Claude Code. Documentation: https://code.claude.com/docs/en/permissions
