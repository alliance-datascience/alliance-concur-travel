---
name: alliance-concur-travel
description: Prepares and fills in SAP Concur travel requests (Travel Request) and expense reports (Expense Report / Expense Claim) for any staff member of the Alliance of Bioversity International and CIAT (CIAT or Bioversity entity, any hub) from receipts, tickets and boarding passes, and builds the supporting expense sheet in Excel and PDF. Use it whenever someone mentions Concur, an expense report or claim, a travel request, a cash advance, per diem, M&I, DSA or trip receipts, or says things like "I need to do the expense report for my trip to…", "help me with Concur", "my report was sent back" or "create my travel request", even if they don't name the skill. ES — legalizar, legalización, reporte de gastos, solicitud de viaje, anticipo, viáticos, "tengo que legalizar el viaje a…", "me devolvieron el reporte". FR — note de frais, demande de voyage.
metadata:
  version: "1.7"
---

# Travel expense reports in SAP Concur (Alliance Bioversity–CIAT)

The goal is for staff to spend minutes, not hours, in Concur, and for every report to cost few credits: you read the receipts, classify, calculate, type and attach; the person decides what only they know, does the few steps the browser can't do, and submits. Reports are almost always sent back for the same reasons (empty required field, wrong expense type, date that doesn't match the receipt, missing receipt, undeclared personal days), so the review beforehand is worth as much as the data entry.

**Language:** talk to the person in their language (Spanish, English, French…). What goes into Concur (purposes, comments) and the expense sheet is written in English, which is what the processors read.

Modes: **expense report** (after the trip; this file), **travel request** (before the trip: `references/travel-request.md`), and **a report sent back** (section at the end). Expense report deadline: **15 calendar days** from the return (Travel Policy). Corporate card charges must be reported with their supporting documents within **40 working days**, or the card is blocked; aim for 15. If it's already late, say so at the start. A report with only **hospitality** charges (Representation - Hospitality Expenses) is the one case that doesn't need a TR: create it from Expense → Create Expense Report, not from a request.

Skill files (read each when a step says so, and only the section you need):

- `references/alliance-concur.md`: expense types, travel policy, CIAT/Bioversity differences, hubs, real Concur screens.
- `references/concur-browser.md`: driving Concur with few steps, copying lines, attaching receipts, what the browser can't do.
- `references/receipts.md`: reading receipts with a helper agent, so images stay out of the main conversation.
- `references/learning.md`: closing every use: lessons for the profile and the required feedback note.
- `references/setup.md`: requirements on Windows, macOS and Linux; installing or emailing IT; fewer permission prompts.
- `references/travel-request.md`: travel request mode.
- `references/maintaining.md`: only for whoever maintains the skill.
- `scripts/check_setup.py` (requirements, Downloads folder, version, unsent feedback), `scripts/files.py` (list, copy, open files; email draft for feedback), `scripts/receipts.py` (PDF text and smaller photos), `scripts/trip.py` (the trip's state and tables), `scripts/expense_sheet.py` (Excel + PDF sheet).
- `assets/profile-template.md`, `assets/field-note-template.md`, `assets/example_sheet.json`.

`<python>` below is `python_for_scripts` from the setup check; run scripts as `<python> "<skill folder>/scripts/<name>.py" …`.

## Non-negotiable rules

- **Never submit (Submit Report) or approve** reports or requests. By submitting, the traveler certifies that the expenses are real; that signature is theirs. Everything stays as a draft.
- **Never type credentials** or approve Authenticator prompts; if Concur asks for a login, the person does it.
- **Never invent data.** An unreadable receipt or a missing amount (e.g. a train notice without a price) is marked as pending and asked about.
- **Never delete** receipts, files or lines unless asked. In Concur the Delete icon sits right next to Attach (browser §5).
- Don't move or rename the original files: work on copies.
- Work only in the account the person opened and is entitled to manage (their own, or someone else's who made them a delegate). If the open account belongs to someone else, say so and confirm before touching anything. Never suggest the administrator proxy to a regular user (`references/concur-browser.md` §1).
- Never send an email or post an issue for the person, and never approve a permission prompt for them: they press Send or Allow.

## Spending few credits

A report's cost is the number of steps times the size of the conversation. So:

1. **No receipt images in the main conversation:** a helper agent reads them (`references/receipts.md`).
2. **The state lives in `trip.json`**, in the trip folder (`scripts/trip.py`), not in the conversation. Each phase below can continue in a **new conversation** ("continue my expense report for <trip>"), which costs much less than one long conversation. When a phase ends and the conversation is already long (receipts read, or more than ~10 lines entered), suggest it in one line.
3. **In Concur, follow `references/concur-browser.md` §0:** batched actions, checks with text instead of screenshots, about 3 calls per line.
4. **Use the scripts' short outputs** (`trip.py status`, `next`, `table`) instead of re-reading files or rewriting tables by hand.

## Working without interruptions

The person is asked things only at the moments in the table under "Getting started". In between, keep working without asking:

- Decision questions go in **one block** after the receipts are read (one at a time only if the person asks for it).
- **One approval:** show the table (`trip.py table`) with the decisions applied. Their yes covers creating the report, entering every line, building the sheet and attaching the receipts. Don't ask "shall I continue?" between lines or steps; give a one-line progress update every ~5 lines.
- Stop and ask only for: a login or Authenticator prompt; deleting anything or downloading a file (always the person's yes); a step only they can do (uploading files, submitting); something that changes money or contradicts the approved table (an unreadable amount, a new receipt, Concur refusing a value after two tries). Anything that doesn't block goes on a list for the end.
- **Permission prompts** come from the app or the browser, not from the skill. Mention once, at the start, how to reduce them (`references/setup.md` §6; for Chrome, "Always allow actions on this site" on Concur). Never approve them for the person.

## First use: the profile

The profile keeps what doesn't change from trip to trip (entity, hub, Accounting Office, reimbursement currency, corporate card, usual codes, travel agency, how the person likes to work, lessons). It lives **outside the skill**, in `~/.claude/alliance-concur-travel/profile.md` (on Windows, `%USERPROFILE%\.claude\alliance-concur-travel\profile.md`), so it isn't shared when the skill is passed on and isn't lost when the skill is updated.

- If it exists, read it at the start; its **Lessons** are checked against the report in phase 4.
- If it doesn't, create it from `assets/profile-template.md`, filling in what you see in Concur and asking only for what's missing. Show the person what you saved.
- At first use, add one question to the decision block: **"Does your hub or office do anything differently in Concur** (expense sheet format, per diem, supplier, what the processor asks for)?" Save the answers as lessons. The skill was tested live only with CIAT accounts in Nairobi; other hubs, such as the Americas, have their own practices (`references/alliance-concur.md` §0.9).
- The skill doesn't need SharePoint or any connector: what matters from the Finance guides is in `references/alliance-concur.md`. What the person teaches you goes into their Lessons and into the feedback note, so nobody has to teach it again.
- If you're helping with a colleague's account, don't save their profile unless the person asks (`~/.claude/alliance-concur-travel/profiles/<name>.md`).
- **Where files last:** under `~/.claude/skills` (Claude Code, the desktop app's Code tab) files persist. In a sandbox that resets with every conversation (a skill uploaded to the Claude chat app, under a path like `/mnt/skills/`), they're lost: at the end give the person the profile as text to keep in a Claude Project or in Claude's memory; at the start, look for it there or ask them to paste it.

## Getting started: the opening message

First, quietly run the setup check (`references/setup.md` §2): it reports the OS, what's missing, admin rights, the real Downloads folder, `python_for_scripts`, a newer version and `unsent_field_notes`. Also run `<python> scripts/trip.py find`: if a trip is in progress, offer to continue it from its phase.

Then send **one single message** with:

1. **Pending feedback**, only if `unsent_field_notes` isn't empty: ask them to send it first, one line per note (`references/learning.md` §2).
2. **Setup**, only if something is missing: the plan from `references/setup.md` §3 (install with their yes, or the email to IT). A newer version: one line with how to update.
3. **What you'll do**, as the 4 phases below in one line each.
4. **What you need**, as a checklist adapted to the case: Concur open and logged in, in the traveler's account, preferably in Chrome with the Claude extension (Claude's Browser pane may not get through the CGIAR sign-in); the receipts (photos or PDFs) in Downloads or in the chat, including Uber/taxis; the agency email or invoice with the **ticket price** and the **boarding passes**; train or bus tickets **with their price**; whether the event provided meals and whether there was a cash advance; the hub's expense sheet template, if the processor asks for one.
5. **When they'll step in:**

   | When | What the person does |
   |---|---|
   | At the start, only if needed | Send the pending feedback note; approve an installation or send the email to IT; log in to Concur |
   | After the receipts are read | Answer the decision questions, in one go |
   | Once, before touching Concur | Approve the table. From then on Claude enters everything without asking |
   | After the lines are entered | Upload the receipts to "Available Receipts" (a few clicks) |
   | After the receipts are attached | Upload the expense sheet PDF to "Report Attachments" |
   | At the end | Approve the lessons, **send the feedback note**, review and submit the report |

6. **Time and credits:** a ~20-receipt report is many browser steps (about an hour). Progress is saved in the trip folder, so a phase can continue in a new conversation to save credits. Pressing stop or typing while you work cuts the current step short; they just say "continue".
7. **Fewer prompts:** the one-line tip on permission prompts (see "Working without interruptions").
8. **First questions**, only those needed to start (whose trip it is, where the files are).

### If no browser is available

Do phase 1 and the sheet, and deliver `trip.py table` in data-entry order with every Concur field (`trip.py next` per line), so the person can type it in. Say so at the start.

## Expense report mode

### Phase 1: Prepare (nothing changes in Concur)

1. **Concur and the TR.** Follow `references/concur-browser.md` §1: find the Concur tab, read **whose account it is**, check the home page (approved requests without a report, drafts; don't touch pending approvals). Open the trip's TR and note its ID, dates, purpose, budget code or AEC, Accounting Office and **each approved line**. Look also at **Available Expenses** (corporate card charges) and **Available Receipts** (receipts already uploaded, e.g. from the Concur mobile app): match them with the receipts you'll read. A receipt with no card charge may be an out-of-pocket expense; a card charge with no receipt needs one. If an Outlook connector is available, Concur notifications (`concursolutions.com`) also help find it.
2. **Trip folder:** `<python> scripts/trip.py init "<downloads_dir>/Expense report - <trip>" --name "<trip>" --currency <reimbursement currency> --supplier "(00000000) N/A"` (the supplier default is for CIAT; leave it out for Bioversity). Then `trip.py set "<trip>" report tr=<ID> approved_mi_usd=<M&I in the TR> title="<Name - Trip - Travel Request X / Expense Report Y>"`.
3. **Read the receipts** as in `references/receipts.md`: `receipts.py scan`, one helper agent, `trip.py import`. Watch for files added later.
4. **Classify and check** with `trip.py table` and `status`:
   - **Official vs. personal days:** compare the TR dates with the **boarding passes** and where the receipts are from. A return flight days after the TR ends, or receipts in another city, mean personal days: ask, don't assume.
   - **Daily meal cap:** M&I approved in the TR ÷ days; flag the days over it.
   - **Hotel nights** come from the hotel invoice (check-in to check-out). Don't ask about a night it doesn't cover unless the trip dates show the person was still away with no other lodging; if you ask, say why.
   - **Rural area:** M&I is claimed per day with percentages, without receipts (`references/alliance-concur.md` §3).
5. **🙋 Decision questions, in one block**, only those that apply and aren't in the profile: personal or corporate cards (with a corporate card, charges appear on their own in "Available Expenses"); who bought the air ticket and where its price is; who paid the train or bus and how much; meals provided by the event or the hotel; until which day the trip was official and which expenses that day were personal; meals shared with others (Hospitality); cash advance and its amount; expenses with no receipt (lost or never given); reimbursement currency (only those valid for their Accounting Office); plus the doubts in `trip.py status`. Every amount you mention says where it comes from (a TR line, the cash advance, a receipt); read the cash advance amount in Concur, never work it out from other figures.
6. **Apply the answers** with `trip.py set` (e.g. `5 status=skip`, `12 payment="Company Paid"`, `3 purpose="Dinner" comment="…"`) and `trip.py add` for lines without a receipt file of their own (e.g. the agency ticket: type, date = issue date, vendor, payment, currency, amount, `sources=<invoice>`; boarding passes with `set <n> sources+=<file>`).
7. **🙋 The one approval:** show `trip.py table` and the totals from `trip.py status`. Every receipt read is either a line or under "Not claimed" with its reason, so the person sees what was left out; food or catering for guests is an expense (Hospitality), never left out. On their yes: `trip.py files "<trip>"` (copies every receipt into `To upload to Concur`, named `06 2026-10-26 Hotel X EUR48.00.jpg`, so each one is recognizable in Concur without opening it; personal expenses and notices without a price stay out) and `trip.py set "<trip>" trip phase=enter`.

### Phase 2: Enter it in Concur

8. **Report and header.** From the approved TR: **"Create Expense Report"** (top right). In Report Details → Report Header: **Reimbursement Currency** (without it Concur won't let them submit); **Personal Travel on this trip** = "Yes" if there were personal days; **Comment**: one line for the processor, e.g. "Official travel 25-30 Oct 2026 (30 Oct = return day). Personal days 31 Oct - 6 Nov at traveler's own cost; not claimed." Save the report ID: `trip.py set "<trip>" report report_id=<ID>`.
9. **Lines.** `trip.py next "<trip>"` gives every field of the next line. Enter it following `references/concur-browser.md` §0 and §3–4 (field order, supplier, Duplicate for meals) and the entity differences in `references/alliance-concur.md` §0.8. After every ~5 lines, record them: `trip.py set "<trip>" 7 status=entered rate=<rate Concur showed> 8 status=entered rate=…`. Criteria:
   - **Corporate card:** the charges are already in "Available Expenses": add them from there (Add Expense → Select from Available Expenses), set the type and attach the receipt; don't create them by hand (they'd be duplicated). Attach the supporting document of every card charge (e-ticket receipt, hotel booking and payment receipts…). They may arrive with type "Undefined" and a default city (PAL: in COP, city Palmira): set the type, city, supplier, request line and comment on each. Corporate card holders shouldn't claim out-of-pocket expenses except in special cases.
   - **Out-of-pocket** (cash or personal card): Out-of-Pocket, comment with the actual vendor and the last digits of the card. CIAT entity: search the supplier by the legal name or tax ID on the invoice (`trip.py next` shows them); "(00000000) N/A" only if it isn't registered. CIAT staff in the Americas: a foreign company registered with its tax ID goes under its real name; if it isn't registered, "(444444444) PAGOS AL EXTRANJERO" (`references/alliance-concur.md` §0.9).
   - **Agency ticket:** "Fare Int." (or "Fare National" if domestic), **Company Paid**, supplier = the agency (search by name), date = ticket issue date, amount from the agency email or invoice, comment with the e-ticket number, flights and whether the return includes personal days.
   - **No receipt:** only with the Missing Receipt Declaration, if the hub accepts it (`references/alliance-concur.md` §2, "Lost receipt"; PAL: a Word form with the date and amount of each expense, signed (an electronic signature is fine) and uploaded as PDF; supplier = the employee; §0.9). Never claim a meal that is already on a hotel receipt.
   - **Train or bus paid by the traveler:** "Fare National", Out-of-Pocket, date = purchase date.
   - **Old purchase dates** trigger "transaction date is older than your company allows": add "Transaction date is the purchase date (dd Mmm), bought in advance of travel on dd Mmm."
   - **Cash advance:** out-of-pocket expenses are offset against it; if money is left over, add a "Cash Advance Return" line for the balance (`references/alliance-concur.md` §5).
   - **Personal days:** their expenses aren't entered. If the ticket cost more because of them, the difference goes as "A/R Employees for Travel and Office Expenses" (needs a quote with the return on the official date; if there isn't one, say so).
10. **Check the whole report at once:** `__rows()` (browser §8) against `trip.py table`: same number of lines and amounts. Then `trip.py set "<trip>" trip phase=attach`.
11. **Expense sheet (Excel + PDF)**, if the processor asks for one. With the hub's own template, follow its format. Otherwise: `<python> scripts/trip.py sheet "<trip>" "<trip>/sheet.json"`, then `<python> scripts/expense_sheet.py "<trip>/sheet.json" "<trip>/Travel expenses <trip>.xlsx" "<trip>/To upload to Concur/<n> Travel expenses <trip>.pdf"`. The `total_usd` it prints must **equal** the expected total that `trip.py sheet` printed and what Concur reimburses (report total minus Company Paid). If `trip.py sheet` refuses, it says which rates are missing: read them in Concur. Without `reportlab`, the person exports the Excel file to PDF.

### Phase 3: Receipts and attachments

12. **🙋 The person uploads the receipts:** give them the steps in `references/concur-browser.md` §7, open the folder for them (`<python> scripts/files.py open "<trip>/To upload to Concur"`) and leave Concur on Expense → Manage Expenses, scrolled to "Available Receipts". When they're done, check that all show up by name.
13. **Attach** each receipt following `references/concur-browser.md` §5 (`trip.py next "<trip>" --for attach` tells which file goes with which line); record them in batches with `status=attached`. For the ticket, attach the agency email or invoice and add the boarding passes.
14. **🙋 The person uploads the sheet PDF** (and the signed missing receipts declaration, if there is one) in Manage Receipts → Manage Attachments → **Add** (browser §6). Then check that the page count went up.

### Phase 4: Review and close

15. **Final review:** View Alerts must show **0 errors**; explain every warning left (the cash advance one and "reconcile Fare" are fixed reminders). No line without a receipt (or, where the hub accepts it, the Missing Receipt Declaration), and every corporate card charge of the trip is in this report. Check the report against the profile's **Lessons** and point out anything that could repeat.
16. **Summary**, separating what the company pays from what is reimbursed, explained in plain words ("the Alliance paid the agency for the ticket; you don't get it back, it's only recorded"):

    | | Reimbursement currency |
    |---|---|
    | Paid by the Alliance (Company Paid / corporate card) | … |
    | Reimbursed to the traveler (Out-of-Pocket, minus advance) | … |
    | **Report total** | … |

    Then what the processor might ask about: days over the cap, large meals that might have been shared, extra ticket cost due to personal days, missed deadline.
17. **Close with `references/learning.md`:** the lessons, and the **feedback note, which is required every time**. Then `trip.py set "<trip>" trip phase=done`.
18. **🙋 The person submits:** tell them exactly where the button is ("Submit Report", top right) and that by submitting the traveler certifies the expenses. You don't submit it.

## When a report is sent back

Find the processor's comment (email from `AutoNotification@concursolutions.com` if there's an Outlook connector, or the Report Timeline in Concur), identify which line failed and why, propose the specific fix and, if they want, fix it in Concur without resubmitting. The processor's comment is a real rule for that hub: always make it a lesson for the profile and put it in the feedback note (`references/learning.md`).

## Keeping the skill up to date

If a field, menu or message doesn't match the references, stop, tell the person what you saw and go with what's on screen; it goes into the feedback note. The Finance guides are from 2023 and the screens change; each hub and entity has its own variations.

Don't edit the skill's own files on a user's machine: their copy would drift and be overwritten by the next update. Fixes come back through feedback notes and a new release. The exception is the person who maintains the skill, when they ask to review feedback, update the skill or publish a release: then follow `references/maintaining.md`.

## Privacy

- Receipts contain personal and financial data. Work with local files; don't upload them to external services or paste them into web searches. The helper agent reads them locally, like you.
- Profiles and trip folders live outside the skill; don't copy them into it. If you update the references, record only general things (forms, messages, office codes, agencies), never an individual's data.
- Feedback notes go to the maintainer by email or to a public GitHub issue: they're anonymous (`references/learning.md`), and only the person sends them.
