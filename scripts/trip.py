#!/usr/bin/env python3
"""Keeps the state of one trip's expense report in <trip folder>/trip.json.

Why: the work survives a cut-off or a new conversation (each phase can start fresh, which saves
credits), Claude doesn't rewrite long tables by hand, and the expense sheet comes straight from
the same data that was entered in Concur.

Usage (TRIP = the trip folder or its trip.json; <python> = python_for_scripts):
    <python> trip.py init TRIP --name "Rome Oct 2026" [--currency USD] [--supplier "(00000000) N/A"]
    <python> trip.py import TRIP [receipts.json]     # add lines from the receipts table (default TRIP/receipts.json)
    <python> trip.py add TRIP key=value ...          # add one line by hand (e.g. the agency ticket)
    <python> trip.py set TRIP 9 status=entered rate=1.085 10-12 status=entered report title="..." trip phase=attach
    <python> trip.py status TRIP                      # short summary: counts, totals, doubts, next line
    <python> trip.py table TRIP                       # Markdown table to show the person once
    <python> trip.py next TRIP [--for enter|attach]   # the next line, with every Concur field
    <python> trip.py files TRIP                       # copy each line's receipts into "To upload to Concur", renamed
    <python> trip.py sheet TRIP OUT.json              # input for expense_sheet.py, built from the lines
    <python> trip.py find [--dir DIR]                 # trips in progress under Downloads

set: a number, list or range (9, 3,5, 10-12) or the words "report" / "trip" selects what the
key=value pairs after it change. "null" clears a value. sources+=PATH adds a file to a line.

receipts.json (written while reading the receipts; one object per file):
  {"source": "<original path>", "kind": "receipt|ticket_invoice|boarding_pass|travel_notice|other",
   "date": "YYYY-MM-DD", "time": "HH:MM", "vendor": "", "legal_name": "", "tax_id": "", "city": "", "country": "",
   "amount": 0.0, "currency": "EUR", "card_last4": "1234", "what": "dinner for 1",
   "type": "<Concur expense type>", "meal": "breakfast|lunch|dinner|incidentals",
   "confidence": "high|low", "doubt": "text if anything is unclear", "skip": "reason, if it isn't claimed"}
Receipts become lines; boarding passes and other documents are listed apart (attach them to the
ticket line with sources+=). Nothing in a line is ever guessed by this script.
"""
import argparse
import json
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

STATUSES = ("todo", "entered", "attached", "skip")
PHASES = ("prepare", "enter", "attach", "review", "done")
PAYMENTS = ("Out-of-Pocket", "Company Paid")
NUMERIC = {"amount", "rate", "usd", "approved_mi_usd"}
MEAL_SLOTS = ("breakfast", "lunch", "dinner", "incidentals")
UPLOAD_DIR = "To upload to Concur"
BAD_CHARS = re.compile(r'[\\/:*?"<>|  ]+')


# ---------- loading and saving ----------

def trip_path(arg):
    p = Path(arg).expanduser()
    return p / "trip.json" if p.is_dir() or p.suffix.lower() != ".json" else p


def load(arg):
    p = trip_path(arg)
    if not p.exists():
        sys.exit(f"No trip.json at {p}. Create it with: trip.py init <folder> --name ...")
    return p, json.loads(p.read_text(encoding="utf-8"))


def save(p, t):
    t["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(t, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)


def parse_value(key, raw):
    if raw == "null":
        return None
    if raw in ("true", "false"):
        return raw == "true"
    if key in NUMERIC or key == "n":
        try:
            return float(raw.replace(",", "")) if key != "n" else int(raw)
        except ValueError:
            sys.exit(f"{key} must be a number, got {raw!r}")
    return raw


def check_line(ln):
    if ln.get("status") not in STATUSES:
        sys.exit(f"Line {ln.get('n')}: status must be one of {', '.join(STATUSES)}")
    if ln.get("payment") and ln["payment"] not in PAYMENTS:
        sys.exit(f"Line {ln.get('n')}: payment must be one of {', '.join(PAYMENTS)}")
    if ln.get("meal") and ln["meal"] not in MEAL_SLOTS:
        sys.exit(f"Line {ln.get('n')}: meal must be one of {', '.join(MEAL_SLOTS)}")


def new_line(t, **kw):
    ln = {"n": max((x["n"] for x in t["lines"]), default=0) + 1, "status": "todo", "date": None, "time": None,
          "type": None, "meal": None, "city": None, "country": None, "vendor": None, "legal_name": None, "tax_id": None,
          "supplier": t.get("default_supplier") or None, "payment": "Out-of-Pocket", "currency": None,
          "amount": None, "purpose": None, "comment": None, "card_last4": None, "sources": [],
          "file": None, "rate": None, "usd": None, "doubt": None}
    ln.update(kw)
    return ln


def sort_key(ln):
    return (ln.get("date") or "9999", ln.get("time") or "99:99", ln["n"])


# ---------- commands ----------

def cmd_init(a):
    folder = Path(a.trip).expanduser()
    if folder.suffix.lower() == ".json":
        folder = folder.parent
    p = folder / "trip.json"
    if p.exists():
        sys.exit(f"{p} already exists; use status/set, or delete it yourself to start over.")
    folder.mkdir(parents=True, exist_ok=True)
    t = {"version": 1, "name": a.name, "phase": "prepare", "default_supplier": a.supplier,
         "report": {"title": None, "tr": None, "report_id": None, "reimbursement_currency": a.currency,
                    "personal_travel": None, "header_comment": None, "approved_mi_usd": None, "notes": []},
         "lines": [], "documents": [], "excluded": [], "pending": [], "created": datetime.now().strftime("%Y-%m-%d %H:%M")}
    save(p, t)
    print(f"CREATED: {p}")


def cmd_import(a):
    p, t = load(a.trip)
    src = Path(a.receipts).expanduser() if a.receipts else p.parent / "receipts.json"
    items = json.loads(src.read_text(encoding="utf-8"))
    if isinstance(items, dict):
        items = items.get("receipts", [])
    known = {s for ln in t["lines"] for s in ln.get("sources", [])} | {d["source"] for d in t["documents"]} | {e["source"] for e in t["excluded"]}
    added = docs = excl = 0
    for r in items:
        s = r.get("source")
        if s in known:
            continue
        if r.get("skip"):
            t["excluded"].append({"source": s, "reason": r["skip"], "date": r.get("date"), "vendor": r.get("vendor"),
                                  "amount": r.get("amount"), "currency": r.get("currency")})
            excl += 1
        elif (r.get("kind") or "receipt") not in ("receipt", "ticket_invoice"):
            t["documents"].append({"source": s, "kind": r.get("kind"), "date": r.get("date"), "what": r.get("what")})
            docs += 1
        else:
            meal = r.get("meal") if r.get("meal") in MEAL_SLOTS else None
            purpose = meal.capitalize() if meal and meal != "incidentals" else (r.get("what") or None)
            comment = ", ".join(x for x in [r.get("vendor"), f"card ending {r['card_last4']}" if r.get("card_last4") else None] if x) or None
            ln = new_line(t, date=r.get("date"), time=r.get("time"), type=r.get("type"), meal=meal,
                          city=r.get("city"), country=r.get("country"), vendor=r.get("vendor"),
                          legal_name=r.get("legal_name"), tax_id=r.get("tax_id"),
                          currency=r.get("currency"), amount=r.get("amount"), card_last4=r.get("card_last4"),
                          purpose=purpose, comment=comment, sources=[s] if s else [],
                          doubt=r.get("doubt") or ("low confidence" if r.get("confidence") == "low" else None))
            t["lines"].append(ln)
            added += 1
        known.add(s)
    t["lines"].sort(key=sort_key)
    if all(ln["status"] == "todo" and not ln.get("file") for ln in t["lines"]):
        for i, ln in enumerate(t["lines"], 1):
            ln["n"] = i
    save(p, t)
    print(f"IMPORTED: {added} lines, {docs} documents, {excl} excluded (from {src.name})")


def cmd_add(a):
    p, t = load(a.trip)
    kw = {}
    for pair in a.pairs:
        if "=" not in pair:
            sys.exit(f"Expected key=value, got {pair!r}")
        k, v = pair.split("=", 1)
        if k == "sources":
            kw[k] = [v]
        else:
            kw[k] = parse_value(k, v)
    ln = new_line(t, **kw)
    check_line(ln)
    t["lines"].append(ln)
    save(p, t)
    print(f"ADDED: line {ln['n']}")


def select(spec, lines):
    nums = set()
    for part in spec.split(","):
        if "-" in part:
            lo, hi = part.split("-", 1)
            nums.update(range(int(lo), int(hi) + 1))
        elif part:
            nums.add(int(part))
    found = [ln for ln in lines if ln["n"] in nums]
    missing = nums - {ln["n"] for ln in found}
    if missing:
        sys.exit(f"No line(s) {sorted(missing)}")
    return found


def cmd_set(a):
    p, t = load(a.trip)
    targets, changed = None, 0
    for tok in a.items:
        if re.fullmatch(r"[\d,\-]+", tok):
            targets = select(tok, t["lines"])
        elif tok == "report":
            targets = [t["report"]]
        elif tok == "trip":
            targets = [t]
        elif "=" in tok:
            if targets is None:
                sys.exit("Say what to change first: a line number, 'report' or 'trip'.")
            k, v = tok.split("=", 1)
            for obj in targets:
                if k == "sources+":
                    obj.setdefault("sources", []).append(v)
                elif k == "notes+":
                    obj.setdefault("notes", []).append(v)
                elif k == "pending+":
                    obj.setdefault("pending", []).append(v)
                elif k == "phase":
                    if v not in PHASES:
                        sys.exit(f"phase must be one of {', '.join(PHASES)}")
                    obj[k] = v
                else:
                    obj[k] = parse_value(k, v)
                if "status" in obj and "lines" not in obj and "reimbursement_currency" not in obj:
                    check_line(obj)
                changed += 1
        else:
            sys.exit(f"Don't understand {tok!r}")
    save(p, t)
    print(f"UPDATED: {changed} value(s)")


def usd_of(ln):
    """Amount in the reimbursement currency: recorded usd, else amount x rate rounded like Concur."""
    if ln.get("usd") is not None:
        return ln["usd"]
    if ln.get("rate") is not None and ln.get("amount") is not None:
        return round(ln["amount"] * ln["rate"] + 1e-9, 2)
    return None


def fmt_amt(ln):
    if ln.get("amount") is None:
        return "?"
    return f"{ln.get('currency') or ''} {ln['amount']:,.2f}".strip()


def cmd_status(a):
    p, t = load(a.trip)
    lines = t["lines"]
    counts = {s: sum(1 for ln in lines if ln["status"] == s) for s in STATUSES}
    print(f"Trip: {t.get('name')} | phase: {t.get('phase')} | {p.parent}")
    print(f"Lines: {len(lines)} (" + ", ".join(f"{s} {n}" for s, n in counts.items() if n) + f") | documents {len(t['documents'])} | excluded {len(t['excluded'])}")
    totals = {}
    for ln in lines:
        if ln["status"] == "skip" or ln.get("amount") is None:
            continue
        cur = totals.setdefault(ln.get("currency") or "?", {})
        cur[ln.get("payment")] = cur.get(ln.get("payment"), 0) + ln["amount"]
    for c, by in totals.items():
        print(f"  {c}: " + ", ".join(f"{pay} {v:,.2f}" for pay, v in by.items()))
    usd = [usd_of(ln) for ln in lines if ln["status"] != "skip" and ln.get("payment") == "Out-of-Pocket"]
    if any(u is not None for u in usd):
        known = [u for u in usd if u is not None]
        print(f"  Out-of-Pocket in reimbursement currency: {sum(known):,.2f} ({len(known)} of {len(usd)} lines have a rate or usd)")
    gaps = [ln["n"] for ln in lines if ln["status"] != "skip" and not all(ln.get(k) for k in ("date", "type", "amount", "currency"))]
    if gaps:
        print(f"Incomplete lines (date/type/amount/currency): {gaps}")
    doubts = [f"{ln['n']}: {ln['doubt']}" for ln in lines if ln.get("doubt")]
    if doubts or t.get("pending"):
        print("Doubts: " + " | ".join(doubts + t.get("pending", [])))
    nxt = next((ln for ln in sorted(lines, key=sort_key) if ln["status"] == "todo"), None)
    if nxt:
        print(f"Next to enter: line {nxt['n']} | {nxt.get('date')} | {nxt.get('type')} | {fmt_amt(nxt)}")
    else:
        nxt = next((ln for ln in sorted(lines, key=sort_key) if ln["status"] == "entered"), None)
        if nxt:
            print(f"Next to attach: line {nxt['n']} | {fmt_amt(nxt)} | {nxt.get('file')}")


def cmd_table(a):
    _, t = load(a.trip)
    print("| # | Date | Expense type | Vendor | City | Amount | Payment | Status | Note |")
    print("|---|---|---|---|---|---|---|---|---|")
    for ln in sorted(t["lines"], key=sort_key):
        typ = (ln.get("type") or "?") + (f" ({ln['meal']})" if ln.get("meal") else "")
        print(f"| {ln['n']} | {ln.get('date') or '?'} | {typ} | {ln.get('vendor') or ''} | {ln.get('city') or ''} | "
              f"{fmt_amt(ln)} | {ln.get('payment') or ''} | {ln['status']} | {ln.get('doubt') or ''} |")
    if t["excluded"]:
        print("\nNot claimed: " + "; ".join(f"{Path(e['source'] or '').name} ({e['reason']})" for e in t["excluded"]))
    if t["documents"]:
        print("Documents (not lines): " + "; ".join(f"{Path(d['source'] or '').name} ({d.get('kind')})" for d in t["documents"]))


def cmd_next(a):
    _, t = load(a.trip)
    want = "todo" if a.for_ == "enter" else "entered"
    lines = sorted(t["lines"], key=sort_key)
    ln = next((x for x in lines if x["status"] == want), None)
    if not ln:
        print(f"No line with status {want}.")
        return
    total = sum(1 for x in lines if x["status"] != "skip")
    print(f"Line {ln['n']} of {total} [{ln['status']}]")
    rows = [("Expense Type", ln.get("type")), ("Transaction Date", ln.get("date")),
            ("City of Purchase", ", ".join(x for x in [ln.get("city"), ln.get("country")] if x)),
            ("Supplier", ln.get("supplier")),
            ("Supplier search (legal name / tax ID)", " / ".join(x for x in [ln.get("legal_name"), ln.get("tax_id")] if x)),
            ("Payment Type", ln.get("payment")),
            ("Amount", fmt_amt(ln)), ("Business Purpose", ln.get("purpose")), ("Comment", ln.get("comment")),
            ("Receipt file", ln.get("file") or ", ".join(Path(s).name for s in ln.get("sources", [])))]
    for k, v in rows:
        print(f"{k}: {v if v not in (None, '') else '-'}")
    if ln.get("doubt"):
        print(f"DOUBT: {ln['doubt']}")


def clean(s, n=30):
    return BAD_CHARS.sub(" ", s or "").strip()[:n].strip() or "receipt"


def cmd_files(a):
    p, t = load(a.trip)
    lines = sorted([ln for ln in t["lines"] if ln["status"] != "skip"], key=sort_key)
    if all(ln["status"] == "todo" and not ln.get("file") for ln in t["lines"]):
        for i, ln in enumerate(sorted(t["lines"], key=sort_key), 1):
            ln["n"] = i
    dest = p.parent / UPLOAD_DIR
    dest.mkdir(exist_ok=True)
    copied = skipped = 0
    problems = []
    for ln in lines:
        names = []
        for k, src in enumerate(ln.get("sources", []), 1):
            s = Path(src).expanduser()
            if not s.is_file():
                problems.append(f"line {ln['n']}: not found {s}")
                continue
            amt = f" {ln.get('currency') or ''}{ln['amount']:.2f}" if ln.get("amount") is not None else ""
            base = f"{ln['n']:02d} {ln.get('date') or 'nodate'} {clean(ln.get('vendor') or ln.get('type'))}{amt}"
            name = (base if k == 1 else f"{base} ({k})") + s.suffix.lower()
            target = dest / name
            if target.exists():
                skipped += 1
            else:
                shutil.copy2(s, target)
                copied += 1
            names.append(name)
        if names:
            ln["file"] = names[0]
            ln["files"] = names
        elif not ln.get("file"):
            problems.append(f"line {ln['n']}: no receipt file")
    save(p, t)
    print(f"FOLDER: {dest}\nCOPIED: {copied} | already there: {skipped}")
    for pr in problems:
        print(f"CHECK: {pr}")


def day_label(iso):
    d = date.fromisoformat(iso)
    suffix = "th" if 11 <= d.day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
    return f"{d.day}{suffix} {d.strftime('%B')}"


def rate_for(lines):
    """Concur's rate for these lines (same date and currency): the recorded one, or derived from usd."""
    rates = {ln["rate"] for ln in lines if ln.get("rate") is not None}
    if len(rates) == 1:
        return rates.pop(), None
    if len(rates) > 1:
        return None, f"different rates recorded: {sorted(rates)}"
    with_usd = [ln for ln in lines if ln.get("usd") is not None and ln.get("amount")]
    if len(with_usd) < len(lines):
        return None, "no rate or usd recorded for line(s) " + ", ".join(str(ln["n"]) for ln in lines if ln.get("usd") is None)
    for cand in sorted(with_usd, key=lambda x: -x["amount"]):
        r = round(cand["usd"] / cand["amount"], 6)
        if all(round(ln["amount"] * r + 1e-9, 2) == round(ln["usd"], 2) for ln in with_usd):
            return r, None
    return None, "no single rate reproduces Concur's amounts; read the exact rate in Concur"


def cmd_sheet(a):
    p, t = load(a.trip)
    rep = t["report"]
    active = [ln for ln in t["lines"] if ln["status"] != "skip" and ln.get("sheet", True) is not False]
    errors, days, other, notes = [], {}, [], []
    for ln in sorted(active, key=sort_key):
        typ = (ln.get("type") or "").lower()
        if typ.startswith("cash advance") or typ.startswith("a/r"):
            notes.append(f"{ln['type']}: {fmt_amt(ln)} (in the report, not in this sheet).")
            continue
        if ln.get("payment") == "Company Paid":
            notes.append(f"{ln.get('type')} ({ln.get('vendor') or ''}): {fmt_amt(ln)}, Company Paid "
                         "(paid by the Alliance; not included in the total above).")
            continue
        if not ln.get("date") or ln.get("amount") is None:
            errors.append(f"line {ln['n']}: missing date or amount")
            continue
        if typ.startswith("meals and incidentals") or typ.startswith("hotel"):
            slot = "lodging" if typ.startswith("hotel") else ln.get("meal")
            if not slot:
                errors.append(f"line {ln['n']}: meal not set (breakfast/lunch/dinner/incidentals)")
                continue
            days.setdefault(ln["date"], []).append((slot, ln))
        else:
            other.append(ln)
    out_days = []
    for d in sorted(days):
        entries = days[d]
        currencies = {ln.get("currency") for _, ln in entries}
        if len(currencies) > 1:
            errors.append(f"{d}: meals in several currencies {sorted(currencies)}; edit that day in the sheet JSON by hand")
            continue
        rate, err = rate_for([ln for _, ln in entries])
        if err:
            errors.append(f"{d}: {err}")
            continue
        cities = []
        for _, ln in entries:
            if ln.get("city") and ln["city"] not in cities:
                cities.append(ln["city"])
        day = {"date": day_label(d), "location": " - ".join(cities), "rate": rate}
        for slot in MEAL_SLOTS + ("lodging",):
            items = [ln for s, ln in entries if s == slot]
            if items:
                day[slot] = [ln["amount"] for ln in items]
                if len(items) > 1:
                    day[f"{slot}_comment"] = f"{slot.capitalize()} receipts: " + ", ".join(
                        f"{ln.get('vendor') or 'receipt'} {ln['amount']:.2f}" for ln in items) + "."
        out_days.append(day)
    out_other = []
    for ln in other:
        rate, err = rate_for([ln])
        if err:
            errors.append(f"line {ln['n']}: {err}")
            continue
        desc = " - ".join(x for x in [ln.get("purpose") or ln.get("type"), ln.get("vendor")] if x)
        out_other.append({"description": desc, "date": day_label(ln["date"]), "currency": ln.get("currency"),
                          "amount": ln["amount"], "rate": rate})
    if errors:
        print("NOT WRITTEN. Fix these first:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    sheet = {"title": a.title or rep.get("title") or t.get("name"), "days": out_days, "other": out_other,
             "notes": list(rep.get("notes") or []) + notes}
    if rep.get("approved_mi_usd") is not None:
        sheet["approved_mi_usd"] = rep["approved_mi_usd"]
    Path(a.out).write_text(json.dumps(sheet, indent=1, ensure_ascii=False), encoding="utf-8")
    usd = [usd_of(ln) for ln in active if ln.get("payment") == "Out-of-Pocket"
           and not (ln.get("type") or "").lower().startswith(("cash advance", "a/r"))]
    expected = f"{sum(u for u in usd if u is not None):,.2f}" if usd and all(u is not None for u in usd) else "unknown (rate or usd missing for some lines)"
    print(f"WRITTEN: {a.out}\nDays: {len(out_days)} | other: {len(out_other)} | notes: {len(sheet['notes'])}\n"
          f"Expected total (Out-of-Pocket lines, amount x Concur rate): {expected}. It must equal the sheet's total_usd.")


def cmd_find(a):
    from check_setup import downloads_dir
    base = Path(a.dir).expanduser() if a.dir else downloads_dir()
    found = sorted(set(base.glob("*/trip.json")) | set(base.glob("*/*/trip.json")))
    if not found:
        print(f"No trips in progress under {base}")
    for p in found:
        try:
            t = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        c = {s: sum(1 for ln in t.get("lines", []) if ln.get("status") == s) for s in STATUSES}
        print(f"{p.parent} | {t.get('name')} | phase {t.get('phase')} | todo {c['todo']}, entered {c['entered']}, "
              f"attached {c['attached']} | updated {t.get('updated')}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("trip"); s.add_argument("--name", required=True)
    s.add_argument("--currency"); s.add_argument("--supplier"); s.set_defaults(fn=cmd_init)
    s = sub.add_parser("import"); s.add_argument("trip"); s.add_argument("receipts", nargs="?"); s.set_defaults(fn=cmd_import)
    s = sub.add_parser("add"); s.add_argument("trip"); s.add_argument("pairs", nargs="+"); s.set_defaults(fn=cmd_add)
    s = sub.add_parser("set"); s.add_argument("trip"); s.add_argument("items", nargs="+"); s.set_defaults(fn=cmd_set)
    s = sub.add_parser("status"); s.add_argument("trip"); s.set_defaults(fn=cmd_status)
    s = sub.add_parser("table"); s.add_argument("trip"); s.set_defaults(fn=cmd_table)
    s = sub.add_parser("next"); s.add_argument("trip"); s.add_argument("--for", dest="for_", choices=["enter", "attach"], default="enter")
    s.set_defaults(fn=cmd_next)
    s = sub.add_parser("files"); s.add_argument("trip"); s.set_defaults(fn=cmd_files)
    s = sub.add_parser("sheet"); s.add_argument("trip"); s.add_argument("out"); s.add_argument("--title"); s.set_defaults(fn=cmd_sheet)
    s = sub.add_parser("find"); s.add_argument("--dir"); s.set_defaults(fn=cmd_find)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
