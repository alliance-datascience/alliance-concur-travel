# Driving Concur in the browser

What was learned filling in a real 23-line report (Nov 2026). Read before touching Concur.

Contents: 0) Spend fewer steps · 1) Which browser · 2) Click and typing rules · 3) Expense forms · 4) Copying similar lines · 5) Attaching receipts · 6) Report attachments · 7) What the browser can't do · 8) Reading the page without screenshots

## 0. Spend fewer steps

Every tool call is a turn, and every turn re-reads the whole conversation. A 20-line report done one click at a time is hundreds of turns. That is where the credits go, not the skill's text. So:

- **Chain predictable actions in one call** with `browser_batch` (both browsers have it: `mcp__Claude_Browser__browser_batch`, `mcp__claude-in-chrome__browser_batch`). Example for one line, with refs from a single `find`: triple-click the date → type → Tab → wait 3 s → triple-click the amount → type → Tab → triple-click the purpose → type → triple-click the comment → type → run `__form()` (§8). One call instead of ten. The batch stops at the first error; look at what it returns.
- **Check with text, not pictures.** Use `__form()`, `__rows()` and `__alerts()` (§8) to verify a form or the list. Take a screenshot only when something unexpected happens or you need coordinates, and pass `scale: 0.5` when the tool accepts it. Don't `zoom` after every field.
- **Locate elements with `find`** (short answers). Avoid `read_page` and `get_page_text` on Concur pages: they're very long.
- **Target: about 3 calls per line.** (1) `find` the fields of the open form, (2) one batch that fills them and ends with `__form()`, (3) one batch that saves and opens the next line. Dropdowns (expense type, city, supplier) need one extra call to pick the option; Duplicate (§4) keeps city and supplier, so most meal lines skip them.
- **Record progress in batches**: after every 5 or so saved lines, one call `<python> scripts/trip.py set "<trip>" 7 status=entered rate=1.085 8 status=entered rate=1.085 …` with the rate Concur showed for each line.
- Don't reload pages you don't need to: it wipes the JS helpers.

These are new in v1.5 and haven't been tested end to end yet. If a batch or a helper doesn't behave as described, go back to single steps, finish the job, and describe what happened in the field note.

## 1. Which browser

- First check where the session is: `mcp__Claude_Browser__tabs_context` (Claude's Browser pane) or `mcp__claude-in-chrome__tabs_context_mcp` (Chrome). Use whichever has a tab on `eu2.concursolutions.com`. For Concur, prefer **Chrome with the Claude extension**: Claude's Browser pane couldn't get through the CGIAR single sign-on (seen Nov 2026). Don't ask the person which browser Concur is open in: check both.
- If neither is connected: for Chrome, the person installs the "Claude in Chrome" extension and signs in with their Claude account; otherwise continue without a browser (see SKILL.md, "If no browser is available").
- Before working, open the profile menu (initials, top right) and read **whose account it is**. It may be a colleague's; say so in the chat. Close the menu with Escape.
- **Acting for someone else** is done as their **delegate**: the account owner adds the person as a delegate in their Concur profile (there's a video in the Finance FAQ). The person logs in with their own account and uses **Act as Another User** (seen Nov 2026), which lists the people who made them a delegate. Confirm on whose behalf they're acting before entering anything. If the traveler isn't in that list, the traveler has to add them as a delegate first.
- The same menu shows **"An Administrator (Proxy)"**. That's only for Concur administrators: never suggest it to a regular user.
- While acting as another user, don't open Concur addresses in the address bar (or with `navigate`): the other user's session is lost and Concur asks to sign in again (seen with the administrator proxy). Move around by clicking.
- If Concur asks for a login, the person does it. Never type credentials or approve Authenticator prompts.
- **Permission prompts.** Claude in Chrome asks before each action on a site unless the person allows more. When it asks on `eu2.concursolutions.com`, the person can choose **"Always allow actions on this site"**: Concur stops asking on every click, other sites keep asking, and Chrome still asks before downloads and sensitive actions. Suggest it once, at the start; the choice is theirs, and you never click Allow for them. The Browser pane may also ask to allow the site once. More in `references/setup.md` §6.

## 2. Click and typing rules

- The window size changes between turns: take a screenshot before using coordinates. Prefer `find`/`read_page` and refs.
- Coordinates from JavaScript: page rects are in CSS pixels; the screenshot frame is smaller. Factor = `innerWidth / screenshot_width` (e.g. 1355/800). Divide the rect by that factor.
- Concur dropdowns aren't `<select>` elements: click the arrow → screenshot → click the option. Don't press Enter when focus is uncertain: it once opened a new request form by mistake.
- Fields that already have a value (Concur pre-fills the last one used): **triple-click** to select and type over it. A single click followed by typing appends the text to the old value.
- In comments (textarea), select-all (`cmd+a` on macOS, `ctrl+a` on Windows/Linux) doesn't work; use triple-click.
- Before saving a line, check it once with `__form()` (§8); `zoom` only if that's unclear.
- The "Save Expense" button saves the line in the draft; it doesn't submit the report. **The skill never touches "Submit Report".**
- If the person stops a step (stop button or Esc), stop, check where the page was left and ask before continuing.

## 3. Expense forms

- **City (City of Purchase):** click the field, click the search box that appears, type the city, wait 2–3 s, pick "City, COUNTRY". The city sets the currency and the day's rate on its own.
- **Supplier:** required for CIAT. Open it, type "N/A", pick "(00000000) N/A". For registered businesses, search by a distinctive word of the legal name on the invoice, or by its tax ID (`trip.py next` shows both): the trade name often isn't what's registered (e.g. "Satguru" → "(KENP000599474Q) SATGURU TRAVEL AND TOUR SERVICES LIMITED"). Use "(00000000) N/A" only when the search finds nothing. CIAT staff in the Americas: a foreign company that isn't registered with its tax ID goes as "(444444444) PAGOS AL EXTRANJERO" instead of N/A (`references/alliance-concur.md` §0.9).
- **Date and rate:** when the date changes, the rate reloads with a delay. Safe order: date → Tab → wait 3 s → amount → Tab. If you save before that, you get "you must provide valid information for: Exchange Rate".
- **USD amount that doesn't update:** if the amount is the same as before it isn't recalculated; type a different value and then the right one (or 16.5 instead of 16.50).
- **Payment Type:** defaults to "Out-of-Pocket"; for the agency ticket change it to "Company Paid".
- **Request:** only shows up for types that were in the TR (Meals and incidentals, Fare Int.) and links itself to the approved line. Local Transport and Fare National with no line in the TR don't show it.
- When saving with something missing you get "This expense has been saved, but it is missing required information…": choose "Yes" to see what's missing.

## 4. Copying similar lines (Duplicate)

For many receipts of the same city and type (meals):

1. Create and save one complete line (type, city, supplier N/A).
2. Tick its checkbox in the list and press **Duplicate** as many times as there are receipts left. The selection stays; each copy keeps the same city and supplier, with the date +1 day.
3. Open each copy and change the date, purpose, amount and comment.
4. The list is sorted by date, newest first: when the date changes the line moves up or down. After saving, look at the list to find the next unedited copy (same amount as the original).

At the end, check that the number of lines and the total match the table.

## 5. Attaching receipts

The person uploads the files to "Available Receipts" (see section 7). Then, for each expense:

1. Open the expense. Without a receipt, the right panel shows "Choose From Available Receipts".
2. Click it. Cards appear with the file name and **three icons packed closely together: Attach, Delete, View**. Find **Attach** by its aria-label, never blindly by position.
3. After attaching, "Receipt attached" appears with the file name under the viewer.
4. The **">"** arrow next to "n of N" moves to the next expense without going back to the list.
5. Several documents for one expense (ticket + boarding passes): attach the first, then **Add** under the viewer and pick the next one. Concur merges them into a single document (it warns they can't be separated). Check that the page counter goes up.

JavaScript helpers (read and locate only; clicks are made with the mouse tool). Paste once per page load, changing the amount → file prefix map:

```js
window.__map = {"€ 48.00":"06 ", "KES 1,808.00":"01 ", "$898.00":"27 "}; // header amount → file name prefix
const F = innerWidth / 800; // 800 = width of the current screenshot
window.__pt = el => { const r = el.getBoundingClientRect(); return [Math.round((r.x + r.width/2)/F), Math.round((r.y + r.height/2)/F)]; };
window.__info = () => {
  const norm = s => s.replace(/[  ]/g, ' ').trim();
  const h = [...document.querySelectorAll('h2')].map(x => norm(x.innerText)).find(t => /(KES [\d,.]+|€ ?[\d,.]+|\$[\d,.]+)$/.test(t)) || '';
  let amt = (h.match(/(KES [\d,.]+|€ ?[\d,.]+|\$[\d,.]+)$/) || [])[1] || null;
  if (amt && amt.startsWith('€') && !amt.startsWith('€ ')) amt = '€ ' + amt.slice(1);
  const ch = [...document.querySelectorAll('button')].find(b => /Choose From Available Receipts/.test(b.innerText));
  return { pos: (norm(document.body.innerText).match(/(\d+) of \d+/) || [])[1], title: h.slice(0, 70), amt, want: window.__map[amt] || null, choose: ch ? window.__pt(ch) : null };
};
window.__card = prefix => {
  const leaf = [...document.querySelectorAll('*')].filter(e => e.childElementCount === 0 && (e.textContent || '').trim().startsWith(prefix));
  if (!leaf.length) return null;
  let c = leaf[0]; for (let i = 0; i < 8 && c; i++) { if (c.querySelectorAll('button').length >= 3) break; c = c.parentElement; }
  c.scrollIntoView({ block: 'center' });
  const b = [...c.querySelectorAll('button')].find(x => ['Attach', 'Add'].includes(x.getAttribute('aria-label')));
  return { name: leaf[0].textContent.trim(), attach: b ? window.__pt(b) : null };
};
```

Cycle per expense: `__info()` → click `choose` → `__card(want)` → click `attach` → check the file name → ">" arrow. Notes:
- Header amounts contain a non-breaking space (`€ 8.05`); that's why they're normalized.
- If `__info()` returns everything empty, the page hasn't finished loading: wait 3 s and try again.
- Reloading the page (navigate) wipes the helpers; paste them again.
- At the end, in the report list, count the `button[aria-label="Attach Receipt"]` buttons: if it's 0, every line has a receipt.

## 6. Whole-report attachments

Manage Receipts → **Manage Attachments** shows all pages of the report. Its **Add** button opens the computer's file picker (it doesn't let you pick from Available Receipts), so the person uploads the expense sheet PDF. Don't touch "Delete" in that window. To check, reopen the window and see that the page counter went up.

## 7. What the browser can't do (the person's part)

- **Upload files.** Instructions for the person: Expense → Manage Expenses → "Available Receipts" section → **"Upload New Receipt"** → go to the "To upload to Concur" folder → select all (Cmd + A on macOS, Ctrl + A on Windows and Linux) → Open. If it doesn't allow multiple files, drag them from Finder, File Explorer or Files onto that section. Opening the folder for them helps: `<python> scripts/files.py open "<path>"`.
- Alternative from a phone: the SAP Concur app (sign in with the CGIAR email → MS Azure → Authenticator) can photograph receipts and upload them; they show up in "Available Receipts".
- **Log in** and approve Authenticator prompts.
- **Submit the report** (Submit Report) and **approve** other people's reports.

## 8. Reading the page without screenshots

Paste once per page load (javascript tool), next to the helpers in §5. They only read; they never click or type.

```js
window.__n = s => (s || '').replace(/\s+/g, ' ').trim(); // \s also covers no-break spaces
// Visible fields of the open form: {"Transaction Date": "10/26/2026", "Amount": "31.40", ...}
window.__form = () => {
  const nameOf = el => {
    const ids = (el.getAttribute('aria-labelledby') || '').split(/\s+/).filter(Boolean);
    const byIds = ids.map(id => document.getElementById(id)).filter(Boolean).map(e => e.innerText).join(' ');
    const lab = el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
    return __n(el.getAttribute('aria-label') || byIds || (lab && lab.innerText) || el.name || '').slice(0, 40);
  };
  const out = {};
  document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]),textarea,select,[role=combobox]').forEach(el => {
    if (!el.offsetParent) return;
    const k = nameOf(el); if (!k) return;
    const v = __n('value' in el && el.tagName !== 'DIV' ? el.value : el.innerText).slice(0, 80);
    if (!(k in out) || v) out[k] = v;
  });
  return out;
};
// Rows of the expense list (one string per row), to compare with trip.py table.
window.__rows = () => [...document.querySelectorAll('table tbody tr')].map(r => __n(r.innerText)).filter(Boolean);
// Errors or warnings shown on the page.
window.__alerts = () => [...document.querySelectorAll('[role=alert],[aria-live=assertive],[class*=error i]')].map(e => __n(e.innerText)).filter(Boolean).slice(0, 10);
```

- If `__form()` returns `{}` or misses a field, the form hasn't finished loading (wait 2 s), or Concur labels that field differently: use `find` for it, and mention it in the field note.
- To check the whole report at once: open the report, `__rows()`, and compare count, dates and amounts with `<python> scripts/trip.py table "<trip>"`. Then `__alerts()` or View Alerts.
