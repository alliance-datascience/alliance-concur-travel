# Reading the receipts with few credits

A receipt photo costs as much as a page of text, and every image read in the main conversation is carried along for the rest of it. So the main conversation doesn't look at receipts: a helper agent reads them and leaves a table in the trip folder.

Contents: 1) Steps · 2) Brief for the helper agent · 3) Rules for the reader

## 1. Steps (main conversation)

1. **Find the files.** `<python> scripts/files.py recent --n 30` shows the newest files in Downloads. Then prepare them:
   `<python> scripts/receipts.py scan "<downloads_dir>" --since <YYYY-MM-DD>` (about two weeks before the trip, to catch tickets bought early), or list the files one by one, or add `--match "<wildcard>"`.
   It prints one line per file: `read` is what to read (a `.txt` with the PDF's text, or a smaller copy of the photo) and `path` is the original. Leave out files that clearly aren't the trip's.
2. **Read them with a helper agent** if the Agent tool is available (Claude Code, desktop Code tab): launch **one** agent with the brief in §2. Choose a cheaper model when the tool lets you (`model: "sonnet"`), unless the main conversation already runs on Sonnet or a smaller model. Its reply is short; the table goes to `<trip folder>/receipts.json`.
   **Without the Agent tool** (e.g. the Claude chat app): read the `read` files yourself, text files first, and write `receipts.json` following §3.
3. **Load the table:** `<python> scripts/trip.py import "<trip folder>"`, then `trip.py table` and `trip.py status`. Don't open the receipts again in the main conversation, except the one or two the agent flagged as doubtful, if the person can't answer the doubt.
4. New files that show up later (people keep adding boarding passes and tickets): scan only those, read them the same way, `trip.py import` again (it skips what's already there).

## 2. Brief for the helper agent

Fill in the angle brackets and pass it as the agent's prompt:

> You're reading travel receipts for an expense report of the Alliance of Bioversity International and CIAT in SAP Concur. First read `<skill folder>/references/receipts.md`, section 3 "Rules for the reader". Then read each file below (the `read` path) and write the result to `<trip folder>/receipts.json`, a JSON array with one object per receipt. Check that it's valid JSON with `<python> -c "import json,sys; json.load(open(sys.argv[1], encoding='utf-8'))" "<trip folder>/receipts.json"`.
> Trip: <cities>, <first day> to <last day>. Cards the traveler is known to use: <last digits, or "unknown">.
> Reply with only: how many entries you wrote, and one line per entry that has a doubt. Don't copy the receipts' contents into your reply.
> Files (id | name | read | path):
> <one line per file from receipts.py scan>

## 3. Rules for the reader

One object per receipt (a file with two receipts gives two objects with the same `source`). Fields:

| Field | What goes in it |
|---|---|
| `source` | The original file: the `path` from `receipts.py scan`, not the `read` copy |
| `kind` | `receipt` (something paid, with an amount) · `ticket_invoice` (agency invoice or e-ticket with a price) · `boarding_pass` · `travel_notice` (itinerary or booking with no price) · `other` |
| `date`, `time` | Date of the purchase as `YYYY-MM-DD`; time as `HH:MM` (24 h) if shown |
| `vendor`, `city`, `country` | Business name as people know it (e.g. the hotel's name); city and country of the purchase, country in English |
| `legal_name`, `tax_id` | The company that issued the invoice (it often differs from the business name, e.g. a hotel billed by "<something> S.A.C.") and its tax ID (NIT, RUC, PIN, VAT…), if printed. Concur's Supplier list is searched by these |
| `amount`, `currency` | Total paid (with tax and tip), as a number; ISO currency code (EUR, KES, COP…) |
| `card_last4` | Last 4 digits of the card, if shown |
| `what` | 2–6 words in English: "dinner for 1", "taxi airport - hotel". For a hotel bill, the nights it covers and any meals it includes ("3 nights 10-13 Nov + breakfast"), so they aren't asked about or claimed again |
| `type` | Concur expense type, below |
| `meal` | For meals, by the time printed on the receipt, not by the kind of food: `breakfast` (before 11:00), `lunch` (11:00–17:00), `dinner` (after 17:00); a single coffee or snack in transit: `incidentals`. No time on the receipt: leave it `null` and say so in `doubt` |
| `confidence` | `high`, or `low` if anything had to be read with effort |
| `doubt` | What's unclear, in a few words; otherwise leave it out |
| `skip` | Only for an exact duplicate of another file (say which). Personal days are the traveler's decision: mention them under `doubt`, never `skip` |

Expense types: meals → `Meals and incidentals` · Uber, taxi, local bus or metro → `Local Transport` · air ticket → `Fare Int.` (international) or `Fare National` · intercity train or bus → `Fare National` · hotel → `Hotel / Room Allowance` · SIM card, insurance, bank or service fees → `Travel Expenses - General & miscellaneous` · visa → `Visas` · a meal for several people, or an invoice for food or catering for guests or participants → `Representation - Hospitality Expenses` (or the workshop line of the TR, if there is one), with a `doubt` asking who attended. These are expenses: never `skip` them.

**Never guess.** If a value can't be read, leave it `null`, set `confidence` to `low` and say why in `doubt`. An invented amount in an expense report is a serious problem for the traveler. Copy only these fields: no other personal data from the receipts.
