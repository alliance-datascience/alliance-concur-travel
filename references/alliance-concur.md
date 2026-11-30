# Reference: Concur rules and forms at the Alliance

Sources (SharePoint Alliance-Finance): "SAP Concur guideline – TR (Travel Request)" (updated version shared in Nov 2026; summarized in `travel-request.md`), "SAP Concur Guideline – ER (Expense Report)" (Oct 2023), "SAP CONCUR Guideline – Alliance Workshops" (Jul 2024), Travel Policy PO-08-BOF v09 (29 Sep 2026), Corporate Credit Card Procedure PRO-182-BOF v00 (Jan 2026) and the note "Travel essentials in Europe" (Nov 2026), plus what was observed while filling in real reports (Nov 2026).

**Section 0 takes precedence over the rest**: it is what was seen on the actual screen. Sections 1–7 come from the guidelines and are useful for rules and context; where a field or expense type name differs, use the one in section 0. How to operate the browser is covered in `concur-browser.md`.

Contents: 0) Actual screen (0.1 General · 0.2 Request · 0.3 Creating the report · 0.4 Header · 0.5 Expense detail · 0.6 Expense types · 0.7 Alerts · 0.8 CIAT vs. Bioversity · 0.9 Hubs, agencies and contacts) · 1) Expense types and accounts · 2) Policy rules · 3) Meals and Incidentals · 4) Currencies · 5) Fields by type (guideline) · 6) Request fields (guideline) · 7) Alerts and support

## 0. Actual screen (verified Nov 2026 on CIAT-entity accounts; the Bioversity details come from the guidelines)

### 0.1 General

- Address: `https://eu2.concursolutions.com` (sign in with CGIAR SSO and Authenticator).
- The language depends on each user's profile: with British English the report is called **Expense Claim**; with US English, **Expense Report**. Read the screen before looking for a button by name. Dates are in MM/DD/YYYY format.
- Paths: requests `/nui/travelrequest`; expenses `/nui/expense` (reports, "Available Expenses", "Available Receipts"); a report `/nui/expense/reports/<id>`; an expense `/nui/expense/reports/<id>/expenses/<id>`.
- Home page: "Requests", "Expense Reports", "Available Expenses" and "Approvals" (items the person must approve as a supervisor: do not touch).
- Company notice on the home page: corporate card expenses have a limit of **40 days** after return. The Corporate Credit Card Procedure says **40 working days** after the trip, with supporting documents; after that the card is blocked. The Travel Policy says 15 calendar days to submit the expense report: aim for 15.
- "View" filters: in Manage Expenses → Active, Sent for Payment (90 Days), Last 90 Days, This Year, Last Year, Date Range; in Manage Requests → Active, Not Submitted, Pending Approval, Approved, Cancelled, Closed, All Requests.

### 0.2 Request (Create New Request)

| Field | Notes |
|---|---|
| Commitment ID | Locked; filled in automatically on submission |
| Travel Type * | International / National |
| Trip Title * | Help text: "Where, When and What, e.g. Rome 15-16 august 2024 finance retreat" |
| Start Date *, End Date * | Duration (Days) is calculated automatically |
| Trip Purpose * | Alliance Workshop · Donors visit · Donors visit & Other · External Meeting · Field trip · Field Trip & Other · Harvest work · Hosted Meeting · HR Travel (Appointment / Compassionate / Relocation / Separation) · Internal Meeting · Non-alliance workshop · Office Visit · Office Visit & Other · OneCG Meeting · OneCG Meeting & Other · Other · Planning · Planting work · Process review and control · Technical Visits · Visit Partners · Visit partners - Others |
| Non Staff, Personal Travel on this trip | Checkboxes |
| Name (Non-staff), ID Number / Nationality (Non-staff), Family Members | Only if applicable |
| Insert CIAT * (1) → Insert ALL * (2) → Insert the AEC * (3) | Cascading list: choosing the code in (1) fills in (2) and (3). Options such as "(CIAT-ALL-XXXXXXXXTV2) Travel". Help text: filter on "Either". Includes "Most Recently Used" |
| UNIT | Locked; comes from the profile |
| Accounting Office * | Three-letter code of the hub that issues the cash advance or processes the report (Nairobi: **NBO**; Americas: **PAL**). Replaces "Cash Advance Entity" and "Travel Office" from the guideline |
| Comment | 500 characters |

"Create Request" saves a draft; it does not submit. In the expected expense lines, M&I and hotel are calculated using the destination's DSA rate (in the request it appears as "Destination City – Room (R) & Per-diem (P) rates in US$", e.g. "(Elsewhere-ES) Elsewhere").

Actual error when submitting with a non-travel AEC: "Unable to proceed: The AEC … Check BUS status, please contact the Finance Team". It was resolved by using the travel AEC (ending in TV2).

### 0.3 Approved request → create the report

The approved request shows **"Create Expense Report"** at the top right, along with the menus Request Details (Request Header / Request Timeline / Audit Trail), Print/Share and Attachments. That button creates the report linked to the TR. Alternative: Expense → Create Expense Report/Claim → "Create from an Approved Request".

### 0.4 Report header (Report Details → Report Header)

Fields: Commitment ID (locked), Report Name *, Report Date, Trip Purpose *, Report Type, CIA * / ALL * / AEC *, Non Staff Name, ID Number / Nationality, Accounting Office *, Report Number, **Personal Travel on this trip** (None Selected / No / Yes), **Reimbursement Currency *** and Comment (500).

- **Reimbursement Currency** is required and must be valid for the Accounting Office; if it is missing, two errors appear that block submission. For NBO, "(USD) US Dollar" and "(KES) Kenyan Shilling" appear at the top. Ask which one: it depends on the account the reimbursement is paid into.
- With personal days: "Personal Travel on this trip" = Yes, plus a line in Comment for the expense processor.

### 0.5 Expense detail

Tabs Details / Itemizations / Allocations. Fields: Expense Type *, Transaction Date *, Business Purpose, City of Purchase *, Payment Type *, Amount *, Currency *, Exchange Rate *, Amount in USD *, Supplier, Request * (only if the type was in the TR), Comment (500), and the receipt viewer (Upload New Receipt / Choose From Available Receipts; with a receipt: Remove / Add / Open). Hotel adds Date Range * and Nights.

- **Supplier is required for CIAT-entity users** even though it has no asterisk (Bioversity does not have this field, according to the guideline): without it you get "PROVEE - You need to enter the name of the supplier". Use "(00000000) N/A" when the merchant is not registered. Some agencies are registered: "(KENP000599474Q) SATGURU TRAVEL AND TOUR SERVICES LIMITED".
- **Payment Type**: "Out-of-Pocket" (paid by the traveler: cash or personal card), "Company Paid" (paid by the Alliance, e.g. the agency ticket) and, with a corporate card, the name of the issuing bank with a card icon. Corporate card purchases arrive automatically in "Available Expenses" with supplier, city and amount; only the type and receipt are missing. "Card Transactions" (in Manage Expenses) shows whether the person has a corporate card loaded.
- **City of Purchase** sets the currency and the exchange rate for the transaction date (Paris/Madrid/Granada → EUR; Nairobi → KES). For a ticket paid in USD, change the currency to USD manually.
- **Request**: links automatically to the approved line of the same type ("10/25/2026, $585.78 - …"). Types with no line in the TR (Local Transport, Fare National) do not show the field and save anyway.

### 0.6 Expense types (full list seen in a CIAT report, Nov 2026)

- **01. Travel**: Hotel / Room Allowance · Hotel / Room Allowance - Manual · Meals and incidentals · Meals and Incidentals - Manual · Travel Expenses - General & miscellaneous · Unsupported Colombia - Meals and Incidentals - Expenses
- **02. Transportation**: Fare Int. (air tkt and other long-distance transport) · Fare National (air tkt and long-distance transport) · Local Transport (short distance, train, taxi, bus, etc.)
- **03. Communication**: Representation - Hospitality Expenses
- **04. Fees**: Visas
- **05. Meetings and Events**: Workshop - (non staff) Meals and Incidentals · Workshops - (non-staff) Accommodation · Workshops - (non-staff) General & Miscellaneous Expenses · Workshops - (non-staff) Ticket Costs
- **06. HR Related Travel**: Travel - Appointment · Travel - Compassionate. · Travel - Relocation · Travel- Repatriation
- **07. Training**: Professional Development (Staff development + travel)
- **08. Accounts Receivable**: A/R Employees for Travel and Office Expenses
- **09. Field Work Activities**: Expenses non-staff - Field operations - wages · General services in official travel · Guides and similar expenses · Representation expenses · Supplies in official travel

Practical use (report accepted as a draft with no errors, Nov 2026):

| Expense | Type | Payment | Date | Supporting document |
|---|---|---|---|---|
| Each meal (urban, actual cost) | Meals and incidentals | Out-of-Pocket | receipt date | receipt |
| Uber, taxi, transfer to the airport or station | Local Transport | Out-of-Pocket | receipt date | receipt or app confirmation |
| Air ticket from the agency | Fare Int. | Company Paid | ticket issue date | agency email or invoice + boarding passes (merged into a single attachment) |
| Intercity train or bus paid by the traveler | Fare National | Out-of-Pocket | ticket purchase date | ticket showing the price |

### 0.7 Alerts observed

Errors (block submission):
- "The Reimbursement Currency you have selected is not valid for this Accounting Office" / "The report header is missing data in this required field(s): Reimbursement Currency".
- "PROVEE - You need to enter the name of the supplier".

Warnings (do not block):
- "You must attach a receipt image to this expense" (only on expenses above the receipt threshold).
- "Please ensure your cash advance is issued by the processor…" (standing reminder).
- "Please ensure you reconcile the expense type Fare National or Fare International…" (standing reminder; it stays even when the ticket is loaded).
- "The transaction date is older than your company allows. Please provide an explanation…" (tickets bought weeks in advance): explain in the comment.

### 0.8 CIAT vs. Bioversity (according to the 2023 guidelines; confirm on screen)

Each employee belongs to one legal entity; it shows in the header fields.

| Topic | CIAT entity | Bioversity entity |
|---|---|---|
| Budget code | Cascading CIAT / ALL / AEC list, e.g. "(CIAT-ALL-XXXXXXXXTV2) Travel". The travel AEC ends in TV | A… - B… - C… code, e.g. "A1301-B100695-C100509". Search filter on "either" |
| Extra fields on each expense | Supplier (required; "(00000000) N/A" if not registered) and Receipts Status; in Palmira, itemizations | No extra fields: Save Expense |
| Default currency | The hub's currency (e.g. COP in Palmira, KES in Nairobi) | USD |
| Non-staff in the TR | Full name + passport/ID and nationality | Name + Supplier ID provided by Accounts Payable (Alliance-AccountsPayableRome@cgiar.org) |
| Personal portion (A/R Employees) | Account 35010 | Account 33002 |
| Report approval flow | Always goes through review (clearance) | May go directly to the expense processor |
| Currencies accepted in Agresso | CIAT list (§4) | Bioversity list (§4) |
| M&I in Palmira | "Unsupported Palmira Per-diem Expenses" exists | Not applicable |
| Travel request | Default currency of other expected expenses: the duty station's; M&I changed to USD; Family Members (HR travel); Commitment ID; Request ID replaces the SV (Soliviaje) | Default currency USD; M&I fixed in USD; non-staff need a Supplier ID from Accounts Payable; Request ID replaces the TA number. Details: `travel-request.md` |

Intra-Alliance expense (contract held by one entity, paid by the other): the other entity's code cannot be entered; write in the Comments of the header and of each expense "Intra-Alliance, the real expense will be covered by <entity> <code>".

### 0.9 Hubs, agencies and contacts

Accounting Office: three-letter code of the hub that processes the report (Nairobi = **NBO**, Americas = **PAL**). If unknown, look it up in one of the person's previous TRs (Request Header).

Institutional travel agencies according to the 2024–2025 travel mapping (confirm with the hub's travel office; they change with contracts):

| Region / hub | Agency |
|---|---|
| Africa (Nairobi and others) | FCM Travel and Satguru Travel ("SATGURU TRAVEL AND TOUR SERVICES LIMITED" is registered as a supplier in Concur) |
| Americas | Carlson Wagonlit (CWT) |
| Asia | FCM (Malaysia), Mayflower (Malaysia), Travel Experts (India), Joytours and Green Paradise (Vietnam, Laos, Philippines) |
| Italy (Rome) | Uvet American Express |
| Montpellier | Havas Voyages |
| Leuven | Omnia Travel (KU Leuven's agency) |

**What has been tested live:** CIAT-entity reports processed in Nairobi (NBO) and in the Americas (PAL), Nov 2026. Other hubs have their own practices. With an account from another hub, ask at the start what the person's office does differently, follow what they say and what's on screen, save it as a lesson in their profile and put it in the field note, so nobody has to explain it again.

Contacts:
- Concur support (access, profiles, errors): Alliance-ITsupport@cgiar.org.
- Corporate card (applications, limit changes, closing, questions): Alliance-CorporateCreditCard@cgiar.org. Applying requires passing the corporate card training first.
- Europe travel office: alliance-traveleurope@cgiar.org.
- Guidelines, videos and FAQs: Alliance-Finance SharePoint ("What you need to know about SAP Concur", "Frequently SAP Concur Asked Questions", "Travel Buddy"). The skill doesn't need them: what matters from them is in this file, so don't search SharePoint for it.
- Each region has Concur "Champions" (go-to users) who answer local questions.

#### Americas: Accounting Office PAL

Seen on two real reports (CIAT entity, Nov 2026); confirm on screen and with the person.

- **Header:** Accounting Office **PAL**; CIA / ALL / AEC fields; Commitment ID; Trip Purpose (e.g. "Alliance Workshop"). The report's base currency is COP and the reimbursement currency can be USD. Each expense goes in the currency it was paid in (e.g. PEN on a trip to Peru); Concur loads the rate from the date and the city, so check every date: the rate changes daily.
- **Supplier** (required; the error mentions "PROVEE"). Search Concur's list by the legal name or the tax ID on the invoice (`trip.py next` shows them): hotels and restaurants are often registered under their company's name, not their trade name.
  - payments to **foreign companies**: search the list by the company's tax ID (and its legal name). If it's registered with its tax ID, use that real supplier; if it isn't, **"(444444444) PAGOS AL EXTRANJERO"** (confirmed by the maintainer, Nov 2026). This rule is **only for CIAT-entity staff in the Americas**: not for Bioversity staff or other regions;
  - a Colombian business: the registered one if the search finds it; otherwise "(00000000) N/A";
  - lines claimed with the missing receipts declaration: **the employee**.
- **Request lines:** each expense is linked to its line of the Travel Request (meals, local transport, hotel).
- **Hotel:** the form asks for the date range and calculates the nights.
- **Corporate card:** the charges arrive in COP, with expense type "Undefined" and city Palmira by default. Fix each one: type, city, supplier, request line and comment. The home page mentions a 40-day deadline.
- **Air tickets:** the agency charges the Alliance directly, so the ticket goes as Company Paid.
- **Expenses without a receipt:** claimed with the office's **missing receipts declaration**, a **Word form**. Prepare the list for it (date, description, currency and amount of each expense); the person fills it in, signs it (an electronic signature is fine), saves it as **PDF** and uploads it to Report Attachments. The expense sheet (list of expenses) goes as an additional attachment.
- **What the reviewer checks:** that a meal claimed without a receipt isn't also on a hotel receipt (a hotel bill that includes meals), and that every corporate card charge is assigned to the trip.

## 1. Expense types and accounts

Staff travel (97… accounts):

| Type (guideline name) | Account | Used for |
|---|---|---|
| Fare – National | 97002 | Domestic ticket or fare (air, train, boat, intercity bus) |
| Fare – International | 97006 | International ticket |
| Local Transportation (Taxis, trains & Buses) | 97206 | Taxi, metro, city bus, commuter train, airport transfers |
| Hotel – Room Allowance | 97202 | Accommodation |
| Meals and Incidentals | 97204 | Meals and incidentals (formerly "per diem") |
| Unsupported Palmira Per-diem Expenses | 97203 | CIAT only |
| Travel Expenses – General & miscellaneous | 97201 | Anything that does not fit the others: SIM/eSIM, travel insurance, airport fees, approved excess baggage |
| Visas | 97220 | Visa, photos, entry permits |
| Representation – Hospitality Expenses | 97224 | Hosting guests and group meals |
| Professional Development | 91244 | Training (course + travel) |
| A/R Employees for Travel and Office Expenses | 33002 (Bioversity) / 35010 (CIAT) | Personal portion of the trip, or a cost paid by a third party |
| Cash Advance Return | — | Unused balance of the cash advance |

Alliance workshops with non-staff participants (94… accounts, purpose "Alliance Workshop"):

| Type | Account |
|---|---|
| Workshops – (non-staff) General & Miscellaneous Expenses | 94202 |
| Workshops – (non-staff) Ticket Costs | 94204 |
| Workshops – (non-staff) Accommodation | 94206 |
| Workshops – (non-staff) Meals and incidentals | 94207 |

Workshop costs (venue, catering, refreshments, M&I paid on site to participants) go in a separate TR raised by the responsible staff member, using 94… accounts. Each non-staff participant has their own TR and their own expense report. Non-staff cannot request a cash advance. Staff attending a workshop use the regular 97… accounts.

HR travel uses the code "(NONAEC) NON AEC" in every budget field and these accounts: Travel - Appointment 91252 · Travel - Reallocation (relocation) 91251 · Travel - Compassionate 91254 (CIAT only) · Travel - Repatriation 69801 (Bioversity) / 65002 (CIAT).

## 2. Policy rules that most often get reports sent back

- **Deadline**: expense report within 15 calendar days after return. Late reports may not be processed. No new cash advance is issued while an earlier one has not been settled with an expense report.
- **TR before anything else**: approved before departure and before any spending, even if the trip costs the Alliance nothing (zero-cost TR with Fare at 0). It also serves as security authorization and for insurance.
- **Receipts**: required except for transactions under USD 25 (corporate card) or USD 15 (other payment methods).
- **Air tickets**: only through the institutional agency; reported with the e-ticket and boarding passes, payment "Company Paid". Tickets bought elsewhere are not reimbursed without an approved exception. Cheapest flexible fare, most direct route. Class: economy for all staff; for trips of 9 hours or more, premium economy or an extra-legroom seat with budget and supervisor approval, business only for SMT members; a documented medical condition goes to the Palmira or Rome Travel Focal Point.
- **Long stopovers** (flights over 10 hours): a stopover over 5 hours allows an airport lounge; over 5 hours at night (11 p.m. to 6 a.m.) or over 10 hours, a hotel.
- **Train**: encouraged; the traveler may buy the ticket and, with budget and supervisor approval, travel first class. **Hired vehicle**: only when there's no other transport, it's cheaper or saves considerable time; include it in the TR if foreseen, otherwise a written justification goes with the expense report.
- **Hotel**: capped at 120 % of the UN rate, with the hotel invoice; a standard single room; room, taxes, service and mandatory charges are reimbursable. In Palmira, stay on campus; off campus it's capped at the guesthouse rate (if campus is full, the actual cost).
- **Hospitality**: receipt + names of attendees, their entity and the reason. The employee deducts their own portion from their M&I. Representation means business hospitality for third parties: internal events and internal workshops aren't representation; when in doubt, the region's Travel Accounting focal point decides before the expense. Card charges that are only hospitality go in their own expense report, which doesn't need a TR.
- **Personal portion (personal days)**: the Alliance pays only the official part. Any non-official deviation (extra days, an extra destination, a different class) is a personal extension at the traveler's cost. Tick "Personal Travel on this trip", do not enter expenses for those days and, if the ticket cost more because of the personal days, charge the difference as A/R Employees. Calculating it requires a quote with the return on the official date; if there is none, flag it.
- **Other items reimbursable with a receipt**: transfers to terminals, local transport, visas and their photos and entry permits, airport fees, excess baggage for official documents (with prior approval), travel insurance, SIM/eSIM. Also a passport renewed early because it ran out of blank pages, or a first passport for local staff who need one for official travel.
- **Travel insurance**: travelers without permanent international coverage must buy health insurance (e.g. Assist Card) at least five business days before the trip. AIARC accident insurance (BTA) only applies if the TR was approved before travelling.
- **Not reimbursable**: miles or rewards, in-room movies, fines, non-work expenses. Vaccines and prophylaxis go to the health insurance (Cigna); if it doesn't cover them, they're reimbursed.
- **Lost receipt**: "Missing Receipt Declaration" form (Manage Receipts → Missing Receipt Declaration). In PAL it's a Word form uploaded as PDF (§0.9).
- **Corporate card**: mandatory for travel expenses for IRS and NRS staff, under the Corporate Credit Card Policy; people who travel less than once a year can use a one-use card or a cash advance instead. Only for official travel and business representation expenses; cash withdrawals are disabled. Every card charge needs its supporting document in the expense report (e-ticket receipt, hotel booking and payment receipts…), except under USD 25. One-use cards issued by the HQ Travel Unit are reconciled by the traveler in the same way. Cardholders should not request a cash advance for hotel and meals, nor out-of-pocket reimbursement.
- **Private car**: UN rate per mile (in USD) plus tolls and parking. If chosen for convenience, the reimbursement can't exceed the economy airfare or train plus terminal transport.
- **Unused tickets and advances**: unused tickets are returned with the unused part of the allowance; if the expense report is lower than the advance, the balance is owed and may be deducted from payroll.
- **Exceptions** to the policy: approved by the Regional Business Operations & Finance Manager or the Regional Travel Focal Point.
- **Multiple overland trips**: a single monthly TR and a single monthly expense report are allowed.
- **Exchange rate**: the rate on the transaction date, which Concur applies automatically.
- Europe only: air tickets in EUR.

## 3. Meals and Incidentals (M&I)

- Daily cap: 80 % of the UN rate for the destination (DSA calculator in Power BI). In practice: M&I amount approved in the TR ÷ days in the TR. Do not make it up.
- Daily split: breakfast 15 %, lunch 30 %, dinner 40 %, incidentals 15 %. Meals can offset each other, but the day's total cannot exceed the cap.
- Meals provided (hotel breakfast, event lunch, hosted dinner): their percentage is deducted.
- **Urban area**: actual cost with receipts (one line per receipt); the cap is still the day's M&I.
- **Rural area**: claimed per day using the percentages, without receipts.
- **Incidentals**: up to 15 % of M&I, no receipt needed. They are actual costs, not an automatic entitlement.
- Earlier policy versions required at least one night away; the 2026 version doesn't mention it.
- Trips longer than 15 calendar days: the daily M&I amount can be set by the person responsible, following the budget holder's guidance, without receipts; the DSA's M&I portion stays the maximum (policy §7.1.8).
- The old guideline asked for a single M&I line with the sheet "Alliance Meals & Incidentals Claim SAP Concur.xlsx"; in current urban reports each receipt is entered and the day-by-day expense sheet is attached (see SKILL.md, step 8).

Cap example: USD 60, hotel with breakfast, lunch provided by the event → claimable that day = 60 × (40 % dinner + 15 % incidentals) = USD 33.

## 4. Currencies enabled in Agresso

If the currency is not on the entity's list, it is recorded as its USD equivalent.

- **Bioversity**: AUD, BIF, CAD, CHF, COP, CRC, CZK, DKK, ETB, EUR, GBP, INR, JPY, KES, MAD, MWK, MYR, NOK, NPR, NZD, PEN, PHP, SEK, THB, UGX, USD, UZS, VND, XAF, XOF, ZAR.
- **CIAT**: AUD, CAD, CDF, CHF, COP, EUR, GBP, HNL, JPY, KES, LAK, MWK, NIO, NOK, PEN, PHP, RWF, TZS, UGX, USD, VND, XOF, ZAR, ZMW, ZWL.

2023 list: if Concur rejects a currency, use USD and flag it.

## 5. Fields by type (according to the 2023 guideline)

- **Transaction Date**: date of the invoice or receipt. For tickets, the issue date.
- **City of Purchase**: where the expense was incurred; it sets the currency.
- **Amount** and **Currency**: actual amount on the supporting document.
- **Hotel**: check-in and check-out as per the invoice (nights are calculated automatically). Total invoice amount.
- **Fare National / International**: amount on the e-ticket or ticket. Company Paid if the agency bought it; Out-of-Pocket if the traveler paid (e.g. a train ticket bought online).
- **A/R Employees**: amount payable by the traveler.
- **Cash Advance Return**: "Remaining" balance of the cash advance, in the default currency. E.g.: advance 500, out-of-pocket expenses 300 → return 200.
- Report status: Report Details → Report Timeline. The report can be **Recall**ed as long as the processor has not approved it.

## 6. Request fields

In `references/travel-request.md`, from the updated TR guideline (Nov 2026): header, expected expenses, allocation, cash advance, submission and cancellation, with the CIAT and Bioversity differences.

## 7. Alerts and support

- **Red** alerts (Error): block submission. Yellow (Warning): do not block.
- HRCOUNTR: the TR needs security clearance. TGCYPPRV: the travel office's or agency's approval to issue the ticket is missing.
- Concur support: Alliance-ITsupport@cgiar.org. Corporate card: Alliance-CorporateCreditCard@cgiar.org.
