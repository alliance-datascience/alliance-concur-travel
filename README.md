# alliance-concur-travel

A Claude skill that prepares **SAP Concur** travel requests (Travel Request) and expense reports (Expense Report / Expense Claim) for any staff member of the **Alliance of Bioversity International and CIAT**, whether in the CIAT or Bioversity entity and at any hub.

*The skill talks to each person in their own language (English, Spanish, French…) and always writes in English in Concur and in the expense sheet.*

## What it does

- Reads receipts, tickets and boarding passes (PDFs or photos) and builds the expense table.
- Asks the questions only the traveler can answer (personal days, who paid what, cash advance, etc.) in one go, and shows the table once for approval. After that it works without asking at every step.
- Fills in the report in Concur through the browser: header, lines and attached receipts. Everything stays **as a draft**.
- Generates the supporting expense sheet (Excel + PDF), with totals that match Concur to the cent.
- Ends with a summary that separates what the Alliance paid (Company Paid) from what is reimbursed.

It **never** submits the report, approves anything or types passwords. The person has to step in at a few points, and the skill says so up front: logging in, answering questions, approving the table once, uploading files, submitting the report and sending the feedback note.

## Install

**Claude app (desktop or claude.ai):** download `alliance-concur-travel.skill` from [Releases](../../releases) and upload it in the skills settings (Capabilities → Skills).

**Claude Code**, macOS or Linux:

```bash
git clone https://github.com/alliance-datascience/alliance-concur-travel.git ~/.claude/skills/alliance-concur-travel
```

Windows (PowerShell):

```powershell
git clone https://github.com/alliance-datascience/alliance-concur-travel.git "$env:USERPROFILE\.claude\skills\alliance-concur-travel"
```

To update: `git -C <that folder> pull`. In the Claude app, download the new `.skill` and upload it again. The skill checks for a newer version at the start of each use and tells you.

## Requirements

Works on **Windows, macOS and Linux**.

- Skills enabled in Claude.
- A browser Claude can drive: the Browser pane in the Claude app or the Claude in Chrome extension. Without a browser, the skill still builds the table and the expense sheet, and the person types the data into Concur.
- A Concur session opened by the person (`eu2.concursolutions.com`).
- Python 3.8+ with `openpyxl`, for the expense sheet. Optional: `reportlab` (PDF of the sheet), `pillow` and `pypdf` (read receipts with fewer credits).

You don't need to check this yourself: at the start of every use the skill runs `scripts/check_setup.py` and tells you what's missing. Python libraries install in your own user folder, so it can install them for you with your OK. For programs (Python, Chrome…) it offers to install them if you're an administrator on your computer; if you aren't, it gives you an email to Alliance IT support, ready to send. It never installs anything without your yes and never types your password.

## First use

The first time, the skill asks for the basics and saves them in `~/.claude/alliance-concur-travel/profile.md` (on Windows, `%USERPROFILE%\.claude\alliance-concur-travel\profile.md`): entity, hub, unit, reimbursement currency, corporate card, travel agency and browser. That profile stays **only on each person's computer**; it is not part of this repo.

In Claude Code or the desktop app's Code tab, the profile file persists between uses. In the Claude chat app each conversation starts from scratch, so the skill hands you the profile as text at the end, to keep in a Claude Project or in Claude's memory.

To start, just tell Claude something like "I need to do the expense report for my trip to Rome" or "help me with Concur".

## Credits and interruptions

Most of the cost of a report is browser steps: each step re-reads the whole conversation. Since v1.5 the skill:

- reads the receipts with a helper agent (on a cheaper model when possible), so the photos don't weigh on the rest of the conversation, and reads PDFs as text;
- keeps the trip's progress in `trip.json`, in the trip folder, so each phase (prepare, enter, attach, review) can continue in a **new conversation**: say "continue my expense report for <trip>";
- fills each Concur line with a few batched steps and checks it with text instead of screenshots;
- asks its questions in one block and the approval once.

Many "allow?" prompts come from the app or the browser. In Chrome, when Claude asks on Concur, choose **"Always allow actions on this site"**. For Claude Code, see `references/setup.md` §6.

## How it learns

The skill learns from every use at two levels, and nothing is saved or shared without your OK:

1. **Your profile (private).** At the end, the skill proposes up to three updates to your profile: settings and **lessons**, such as what a processor asked for or why a report was sent back. Next time it checks your report against those lessons before you submit.
2. **The skill itself (shared, required).** At the end of every use the skill writes an anonymous **field note**: how it went, what didn't match, how big the job was and how many times you had to step in. **Sending it is part of using the skill**: it's how the skill gets better and cheaper for everyone. Send it in one of two ways:
   - **email** to l.llanos@cgiar.org: the skill opens a ready draft in your mail app and you press Send;
   - or, with a GitHub account, [open a Field note issue](../../issues/new/choose) and paste it (issues here are public).

   The skill never sends it for you. If you don't send it, it stays saved on your computer and the next use starts by asking you to send it. The maintainer reviews the notes, updates the references and publishes a new release.

Reports that were sent back are the most valuable source: each processor comment is a real rule for that hub.

## Contents

| File | Purpose |
|---|---|
| `SKILL.md` | The skill's instructions: steps, when the person steps in, rules |
| `references/alliance-concur.md` | Alliance travel policy and Concur screens: expense types, CIAT vs Bioversity, hubs, agencies, contacts |
| `references/concur-browser.md` | How to drive Concur forms from the browser |
| `references/receipts.md` | Reading receipts with a helper agent, and the rules it follows |
| `references/learning.md` | Closing every use: lessons for the profile and the required feedback note |
| `references/travel-request.md` | Travel request mode |
| `references/setup.md` | Requirements by OS, what to do if something is missing, email to IT, fewer permission prompts |
| `scripts/check_setup.py` | Checks requirements, admin rights, Downloads folder, version and unsent feedback |
| `scripts/files.py` | Lists, copies and opens files the same way on every OS; opens the feedback email draft |
| `scripts/receipts.py` | Extracts the text of PDF receipts and makes smaller copies of photos |
| `scripts/trip.py` | Keeps the trip's state (`trip.json`): tables, next line, renamed receipt copies, expense sheet input |
| `scripts/expense_sheet.py` | Generates the expense sheet (Excel + PDF) |
| `assets/example_sheet.json` | Sample input for the script |
| `assets/profile-template.md` | Template for each person's profile, including lessons |
| `assets/field-note-template.md` | Template for the anonymous field note |
| `references/maintaining.md` | For the maintainer: processing field notes and publishing releases |
| `.github/ISSUE_TEMPLATE/field-note.yml` | The "Field note" issue form |

## Status

Tested end to end on a real 23-line report (CIAT, personal card, Nairobi, Nov 2026) and used on two reports processed in the Americas (PAL, Nov 2026), whose rules are in `references/alliance-concur.md` §0.9. These parts come from the Finance guides and haven't been tested live yet: the corporate card flow, Bioversity specifics and the delegate option. The v1.5 changes to save credits (helper agent, `trip.json`, batched browser steps, text checks) were tested with sample files, not yet on a real report in Concur: the first real uses and their feedback notes will tell. If something in Concur doesn't match, the skill says so, goes with what's on screen and drafts a field note.

Hosted in the alliance-datascience GitHub organization; it is not an official tool of the Alliance's Finance team. Alliance policy always takes precedence over what's written here.

## Privacy

Don't commit receipts, expense sheets, profiles or anyone's data to this repo; the `.gitignore` blocks the most common formats. Before using the skill with financial information, check that the Alliance's AI use policy allows it.
