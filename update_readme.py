"""Update the Advent of Code progress table in the README beside this script."""
import os
import re
import tempfile
from datetime import date
from pathlib import Path


START_YEAR = 2015
END_YEAR = date.today().year  # Use a number such as 2026 to set a fixed limit.
DAYS_FROM_2025 = 12  # Default for new years. Set a year's capacity in its README row.

README = Path(__file__).with_name("README.md")
ROW = re.compile(
    r'(?P<open><tr>\s*<td align="center">)(?P<year>\d{4}|Total)'
    r'(?P<middle></td>\s*<td align="center">)(?P<stars>\d+)(?P<suffix>\*?)'
    r'(?P<separator></td>\s*<td align="center">)(?P<maximum>\d+)'
    r'(?P<close></td>\s*</tr>)', re.IGNORECASE
)
PROGRESS = re.compile(
    r'(<th align="center">Total Progress:</th>\s*<th align="center">)\d+\*/\d+',
    re.IGNORECASE
)
UPDATED = re.compile(r"> Last updated: [^\r\n]*")
LATEST = re.compile(r"<br\s*/?>La(?:te|ste)st Puzzle Solved: ([^\r\n]*)", re.IGNORECASE)


MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)


def ask_update_date():
    print("UPDATE DATE - Format: DD MM YY\n")
    while True:
        value = input("Date updated: ").strip()
        match = re.fullmatch(r"([0-9]{1,2})(st|nd|rd|th)\s+([a-z]+)\s+([0-9]{4})", value, re.I)
        if not match or match[3].title() not in MONTHS:
            print("ERROR: Enter a date like 17th December 2026.")
            continue
        day = int(match[1])
        month = match[3].title()
        try:
            date(int(match[4]), MONTHS.index(month) + 1, day)
        except ValueError:
            print("ERROR: That date does not exist. Check the day, month and year.")
            continue
        suffix = "th" if 11 <= day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
        if match[2].lower() != suffix:
            print(f"ERROR: Use {day}{suffix} for this day.")
            continue
        return f"{day}{suffix} {month} {match[4]}"


def ask_number(label, minimum, maximum):
    while True:
        value = input(f"{label}: ").strip()
        if value.isdecimal() and len(value) <= 10 and minimum <= int(value) <= maximum:
            return int(value)
        print(f"ERROR: {label} must be between {minimum} and {maximum}.")


def ask_parts():
    while True:
        parts = {part.strip() for part in input("Puzzle parts solved (1, 2 or 1,2 for both): ").split(",")}
        if parts <= {"1", "2"}:
            return parts
        print("ERROR: Enter 1, 2 or 1,2.")


def format_row(template, label, stars, maximum):
    return (f"{template['open']}{label}{template['middle']}{stars}*"
            f"{template['separator']}{maximum}{template['close']}")


def main():
    if not 1000 <= START_YEAR <= END_YEAR <= 9999:
        raise ValueError("Check START_YEAR and END_YEAR. Use four-digit years in ascending order.")
    original = README.read_bytes()
    readme = original.decode("utf-8")
    newline = "\r\n" if "\r\n" in readme else "\n"
    total_rows = [m for m in ROW.finditer(readme) if m["year"].lower() == "total"]
    latest = LATEST.search(readme)
    if len(total_rows) != 1 or not latest or not UPDATED.search(readme) or not PROGRESS.search(readme):
        raise ValueError("Check the README's Total row, Total Progress, last updated and latest puzzle labels.")
    total = total_rows[0]
    table_start = readme.lower().rfind("<table", 0, total.start())
    table_end = readme.lower().find("</table>", total.end())
    if table_start < 0 or table_end < 0:
        raise ValueError("The Total row must be inside the HTML progress table.")
    rows = {}
    for match in ROW.finditer(readme, table_start, table_end):
        if match["year"].isdecimal():
            key = int(match["year"])
            if key in rows:
                raise ValueError(f"Two progress rows found for {key}.")
            rows[key] = match
    year_cells = re.findall(r'<tr>\s*<td\b[^>]*>\s*\d{4}\s*</td>', readme[table_start:table_end], re.I)
    if len(year_cells) != len(rows):
        raise ValueError("A year row has an unexpected format. Check its star count and maximum.")

    updated = ask_update_date()
    print("\nAdvent of Code puzzle details")
    year = ask_number("Puzzle year", START_YEAR, END_YEAR)
    row = rows.get(year)
    if year <= 2024:
        days = 25
    elif year <= 2026:
        days = 12
    elif row:
        days = int(row["maximum"]) // 2
    else:
        days = DAYS_FROM_2025
    if days < 1 or (row and int(row["maximum"]) != days * 2):
        raise ValueError(f"Check the maximum for {year} in the README. Expected {days * 2} stars.")
    day = ask_number("Puzzle day", 1, days)
    parts = ask_parts()
    puzzle = f"{year} Day {day} Part " + " & ".join(sorted(parts))
    if re.match(rf"{year}\s+Day\s+{day}\b", latest[1], re.I):
        print(f"WARNING: {year} Day {day} is the latest recorded puzzle. Only add newly earned stars.")
        if input("Continue anyway? (y/n): ").strip().lower() != "y":
            print("Update cancelled.")
            return

    stars = (int(row["stars"]) if row else 0) + len(parts)
    if stars > days * 2:
        raise ValueError(f"This would exceed the {days * 2} stars available for {year}.")
    # Totals reflect every displayed year, even if the input range is narrowed.
    earned = sum(int(m["stars"]) for m in rows.values()) + len(parts)
    possible = sum(int(m["maximum"]) for m in rows.values())
    if not row:
        possible += days * 2
    edits = [(total.start(), total.end(), format_row(total, "Total", earned, possible))]
    if row:
        edits.append((row.start("stars"), row.end("suffix"), f"{stars}*"))
    else:
        # Follow the ordering and indentation of the existing annual rows.
        years = list(rows)
        descending = len(years) > 1 and years[0] > years[-1]
        anchor = next((m for y, m in rows.items() if (y < year if descending else y > year)), total)
        before = readme[readme.rfind("\n", 0, anchor.start()) + 1:anchor.start()]
        indent = before if not before.strip() else ""
        new_row = format_row(anchor, year, stars, days * 2)
        edits.append((anchor.start(), anchor.start(), new_row + newline + indent))
    for start, end, replacement in sorted(edits, reverse=True):
        readme = readme[:start] + replacement + readme[end:]
    readme = PROGRESS.sub(lambda m: f"{m[1]}{earned}*/{possible}", readme, count=1)
    readme = LATEST.sub(lambda m: f"<br>Latest Puzzle Solved: {puzzle}", readme, count=1)
    readme = UPDATED.sub(lambda m: f"> Last updated: {updated}", readme, count=1)

    with tempfile.NamedTemporaryFile(dir=README.parent, delete=False) as temp:
        draft = Path(temp.name)
    try:
        draft.write_bytes(readme.encode("utf-8"))
        if README.read_bytes() != original:
            raise ValueError("README.md changed while you were entering the puzzle. Please retry.")
        os.replace(draft, README)
    finally:
        draft.unlink(missing_ok=True)
    print(f"\nREADME UPDATED SUCCESSFULLY\nDate: {updated}\nPuzzle: {puzzle}")
    print(f"Stars added: {len(parts)}\nYear progress: {stars}*\nTotal progress: {earned}*/{possible}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(f"ERROR: {error}")
