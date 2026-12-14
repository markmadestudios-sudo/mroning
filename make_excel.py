"""Build the daily lead workbook: uv run --with openpyxl make_excel.py leads/leads-YYYY-MM-DD.json"""
import csv
import json
import sys
import unicodedata
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

# (header, json key, column width, required)
COLUMNS = [
    ("Business", "business", 30, True),
    ("Type", "type", 18, True),
    ("Town", "town", 18, True),
    ("Address", "address", 34, True),
    ("Phone", "phone", 17, True),
    ("Maps link", "maps_url", 14, True),
    ("Rating", "rating", 8, False),
    ("Reviews", "reviews", 9, False),
    ("Online presence", "online_presence", 30, True),
    ("Checks run", "checks", 55, True),
    ("Opening hook (ES)", "opening_hook", 55, True),
    ("Call status", None, 16, False),
    ("Notes", "notes", 30, False),
]
STATUSES = '"Sin llamar,No contesta,Interesado,Volver a llamar,Vendido,No interesado,No llamar"'


def phone_key(value):
    return "".join(c for c in str(value or "") if c.isdigit())[-9:]


def name_key(name, town):
    def plain(text):
        text = unicodedata.normalize("NFKD", str(text or "").casefold())
        return "".join(c for c in text if c.isalnum())

    return plain(name), plain(town)


def seen_before(source):
    """Phones and name+town pairs from history, do-not-call and every earlier lead file."""
    phones, names, rows = set(), set(), []
    project = Path(__file__).parent
    today = source.stem.removeprefix("leads-")
    for filename in ("history.csv", "do_not_call.csv"):
        with open(project / filename, encoding="utf-8-sig", newline="") as handle:
            # today's history rows are this run's own, so a rebuild still works
            rows += [r for r in csv.DictReader(handle) if filename != "history.csv" or r["date"] != today]
    for earlier in (project / "leads").glob("leads-*.json"):
        if earlier.resolve() != source.resolve():
            rows += [{**r, "name": r.get("business")} for r in json.loads(earlier.read_text(encoding="utf-8-sig"))]
    for row in rows:
        if phone_key(row.get("phone")):
            phones.add(phone_key(row.get("phone")))
        names.add(name_key(row.get("name"), row.get("town")))
    return phones, names


def main(source):
    source = Path(source)
    leads = json.loads(source.read_text(encoding="utf-8-sig"))

    phones, names = seen_before(source)
    problems = []
    for number, lead in enumerate(leads, 1):
        label = f"lead {number} ({lead.get('business')})"
        missing = [key for _, key, _, required in COLUMNS if required and not str(lead.get(key) or "").strip()]
        if missing:
            problems.append(f"{label}: missing {', '.join(missing)}")
        phone, name = phone_key(lead.get("phone")), name_key(lead.get("business"), lead.get("town"))
        if phone in phones or name in names:
            problems.append(f"{label}: DUPLICATE, already checked or listed before")
        if phone:
            phones.add(phone)
        names.add(name)
    if problems:
        sys.exit("No file written:\n" + "\n".join(problems))

    book = Workbook()
    sheet = book.active
    sheet.title = "Leads"
    sheet.append([header for header, *_ in COLUMNS])
    for lead in leads:
        sheet.append([lead.get(key) if key else "Sin llamar" for _, key, _, _ in COLUMNS])

    for index, (_, key, width, _) in enumerate(COLUMNS, 1):
        head = sheet.cell(1, index)
        head.font = Font(bold=True, color="FFFFFF")
        head.fill = PatternFill("solid", fgColor="1F4E78")
        sheet.column_dimensions[head.column_letter].width = width
        for row in range(2, len(leads) + 2):
            cell = sheet.cell(row, index)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(cell.value, str):
                cell.data_type = "s"  # scraped text must never run as a formula
            if key == "maps_url" and str(cell.value).startswith("https://"):
                cell.hyperlink, cell.value, cell.style = cell.value, "Open map", "Hyperlink"

    status = DataValidation(type="list", formula1=STATUSES)
    sheet.add_data_validation(status)
    status.add(f"L2:L{max(len(leads) + 1, 2)}")
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = sheet.dimensions

    target = source.with_suffix(".xlsx")
    book.save(target)
    print(f"{target}: {len(leads)} leads" + ("" if len(leads) >= 10 else " (below the 10 target)"))


if __name__ == "__main__":
    main(sys.argv[1])
