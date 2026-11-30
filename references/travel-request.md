# Travel request mode (before the trip)

Source: the Finance team's "SAP Concur guideline – TR (Travel Request)", updated version shared in Nov 2026, plus what was seen on screen (`references/alliance-concur.md` §0.2). If the screen differs, go with the screen and put it in the feedback note. This guide covers the request only; the expense report is in SKILL.md.

Contents: 1) Rules · 2) Questions · 3) Header · 4) Expected expenses · 5) Allocation · 6) Cash advance · 7) Before the person submits · 8) After submitting

## 1. Rules

- The TR must be **approved before departure and before any expense**, even when the trip costs the Alliance nothing: it is also the security clearance, the AIARC business travel accident insurance (BTA) and ISOS traveler tracking.
- Travelers without permanent international coverage must buy travel health insurance (e.g. Assist Card) at least five business days before the trip.
- A class other than economy needs approval (premium economy or an extra-legroom seat for 9 hours or more, with budget and supervisor approval; business only for SMT): attach it to the TR. A hired vehicle, if foreseen, goes in the TR too. Policy rules: `references/alliance-concur.md` §2.
- A TR is raised from the traveler's own account or by a **delegate** (`references/concur-browser.md` §1). Nobody submits a TR for a colleague from their own account.
- You fill in the draft; the person submits it (Submit Request opens a confirmation window that is theirs).

## 2. Questions, in one block

Ask only what the profile and the person's message don't answer:

- Destination(s), stopovers (layovers), start date (first day of travel) and end date (return).
- Purpose (Trip Purpose list in `references/alliance-concur.md` §0.2). For "Alliance Workshop", the workshop rules in §1 of that file apply.
- Budget code or AEC. If they don't know it: the PLANS officer (research units) or the FP&A officer (non-research units). HR travel (appointment, relocation, repatriation, compassionate): "(NONAEC) NON AEC" in every code field.
- Will any expense go to another budget code, or be incurred outside their duty station? (Allocation, §5.)
- The ticket: the agency's quote, or paid by a third party (then Fare at 0). Will someone else cover hotel or meals?
- Personal days during the trip.
- Cash advance: amount and currency (USD or their entity's default currency).
- Only if it applies: a non-staff traveler, or family members on HR travel.

## 3. Header

Start with **+ New → Start a Request**, or Requests → Manage Requests → Create New Request.

| Field | What goes in |
|---|---|
| Travel Type * | National if the trip is within the country; otherwise International |
| Trip Title * | Max 32 characters: where – when – what. It goes to Agresso |
| Trip Purpose * | From the list; it goes to Agresso |
| Start Date, End Date | First day of travel, return date. Duration is calculated |
| Non Staff | For a non-staff traveler. CIAT: full name as in the passport or ID, plus ID/passport number and nationality. Bioversity: full name, plus the Supplier ID that Accounts Payable gives before submitting (Alliance-AccountsPayableRome@cgiar.org). No cash advance for non-staff |
| Personal Travel on this trip | Tick if there are personal days (not for non-staff) |
| Family Members | HR travel only (CIAT): one TR per family member travelling |
| Budget code | Bioversity: the A… - B… - C… code, filter "either". CIAT: Insert CIAT = CIAT, Insert ALL = ALL, Insert the AEC = the travel AEC (ends in TV). It becomes the default for every expected expense |
| UNIT | Filled by the system |
| Accounting Office * | Three-letter code of the duty post (NBO, PAL…). For non-staff, the entity of the person preparing the TR |
| Comment | The Intra-Alliance note when the other entity pays (§0.8 of `references/alliance-concur.md`) |
| Commitment ID | CIAT only; filled in automatically after submitting |

**Create Request** saves the draft and gives the Request ID (it replaces Bioversity's TA number and CIAT's SV "Soliviaje").

## 4. Expected expenses

Add one per expected cost. The list is the same for both entities, except that **Travel - Compassionate** is CIAT only. Accounts are in `references/alliance-concur.md` §1. Groups as shown in Concur: 01 Travel (Hotel / Room Allowance, Meals and incidentals, Travel Expenses - General & miscellaneous) · 02 Transportation (Fare - International [tickets], Fare - National (tickets), "Local Tansportation (taxis, trains & Buses)", spelled that way) · 03 Communication (Representation - Hospitality Expenses) · 04 Fees (Visas) · 05 Meetings and Events (four Workshop (non-staff) types) · 06 HR Related Travel · 07 Training (Professional Development) · 9 Accounts Receivable (A/R Employees for Travel and Office Expenses).

| Expected expense | How to fill it in |
|---|---|
| **Fare - International / National**, one per ticket (also Workshops (non-staff) Ticket Costs) | Date: the start date by default. Amount: the agency's quote. Origin and destination countries (the final destination; the others in Comments). **Transit country is required** (the layovers). Comments: the full itinerary (approvers and processors read it). Currency: the traveler's reimbursement currency by default; Bioversity can change it. Ticket paid by a third party, or a zero-cost TR: Fare at **0** |
| **Meals and incidentals**, **Hotel / Room Allowance** | Destination country and city. **City/Currency: always "\*US"**. Currency USD: fixed for Bioversity; CIAT users whose reimbursement currency isn't USD change it to USD. Concur calculates the estimate with the DSA rate when you save. Days can be reduced, not increased |
| Local transport, General & miscellaneous, Visas, Workshops (non-staff) General / Accommodation / Meals, Professional Development | Amount typed by hand. Currency by default: USD for Bioversity, the duty station's local currency for CIAT; both can be changed |
| Intercity train or bus | As Fare National, so it isn't missing at expense report time |
| **Personal portion** of the trip | A/R Employees for Travel and Office Expenses, in the TR and later in the expense report |

Estimates: let Concur calculate M&I and hotel, or ask for the value from the DSA calculator on Power BI. Never make up an amount.

## 5. Allocation

An expense charged to another budget code, or incurred outside the traveler's duty station (another entity code): tick it in the summary → **Allocate** → by percentage or by amount → Add → the new budget code and/or entity → Add to List → Save. The summary marks allocated expenses.

## 6. Cash advance

- Request Details → **Add Cash Advance**: an amount based on the expected expenses; currency **only USD or the entity's default currency**. Not for non-staff: a red alert blocks it.
- Status: Not Submitted while the TR is being approved → Pending Issue (with the processor) → **Issued** (it then shows up in the expense report on its own) or **Returned** (the processor sends it back with a comment). It's paid once it's booked in Agresso.

## 7. Before the person submits

Show the draft once: title, purpose, dates, expected expenses with totals, allocations and the cash advance. Their yes covers filling it in Concur (`references/concur-browser.md` §0: batches, text checks). Then check:

- Attachments in the summary (Attachments → Attach Documents): the agency's itinerary and quote, and any special authorization (e.g. an email approving a travel class other than the entitled one).
- The cash advance, if any; the budget and entity allocations.
- Alerts: red ones block. **HRCOUNTR** = security clearance needed; **TGCYPPRV** = a ticket to issue, with the travel office or agency's clearance.

Leave it as a draft and tell the person where **Submit Request** is.

## 8. After submitting

- Request Details → **Request Timeline** shows where it is in the approval flow. The security clearance and the approval arrive by email.
- **Recall**: before the final approval the TR can be recalled, edited and submitted again.
- Trip cancelled: **Cancel Request**, with a comment (for CIAT it also cancels the commitment number). If expenses were already incurred (visa, issued ticket), don't cancel: an expense report is still needed. Never use Close Request.
- **Copy Request** copies a request with its expected expenses, useful for a repeated trip.

Close with `references/learning.md` (lessons and the required feedback note).
