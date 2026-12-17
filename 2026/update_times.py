"""Run beside README.md in a four-digit Advent of Code year folder."""
import os
import re
import tempfile
from datetime import date
from pathlib import Path


FOLDER = Path(__file__).resolve().parent
README = FOLDER / "README.md"
DAYS = 12
START = "<!-- puzzle-times:start -->"
END = "<!-- puzzle-times:end -->"
EMPTY = "—"


def duration(seconds):
    hours, rest = divmod(seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"


def seconds_from_text(text):
    fields = text.strip().split(":")
    if not 1 <= len(fields) <= 3 or any(not re.fullmatch(r"[0-9]{1,8}", f) for f in fields):
        raise ValueError("Use minutes, MM:SS or H:MM:SS.")
    numbers = list(map(int, fields))
    if any(n >= 60 for n in numbers[1:]):
        raise ValueError("Each number after a colon must be between 0 and 59.")
    if len(numbers) == 1:
        return numbers[0] * 60
    if len(numbers) == 2:
        return numbers[0] * 60 + numbers[1]
    return numbers[0] * 3600 + numbers[1] * 60 + numbers[2]


def date_label(entries):
    dates = [entries.get(p, (None, None))[1] for p in (1, 2)]
    if dates[0] and dates[1] and dates[0] != dates[1]:
        return f"P1: {dates[0]}<br>P2: {dates[1]}"
    return dates[0] or dates[1] or EMPTY


def table_row(values, tag="td"):
    cells = [f'<{tag} align="center">{value}</{tag}>' for value in values]
    if tag == "th":
        return "  <tr>\n    " + "\n    ".join(cells) + "\n  </tr>"
    return "  <tr>" + "".join(cells) + "</tr>"


def render(year, records, latest=EMPTY, updated=EMPTY):
    totals = [sum(parts[p][0] for parts in records.values() if p in parts) for p in (1, 2)]
    solved = sum(len(parts) for parts in records.values())
    lines = [
        START, f"# Advent of Code {year} — Solve times", "", "## ⭐ Progress",
        f"> Last updated: {updated}", f"<br>Latest Puzzle Solved: {latest}",
        "<table>",
        table_row(["Total Progress:", f"{solved}*/{2 * DAYS}"], "th"),
        table_row(["Total Time:", duration(sum(totals))], "th"),
        "</table>",
        "", "<table>", table_row(["Puzzle", "Part 1", "Part 2", "Date solved"], "th"),
    ]
    for day in range(1, DAYS + 1):
        entries = records.get(day, {})
        times = [duration(entries[p][0]) if p in entries else EMPTY for p in (1, 2)]
        puzzle = f'<a href="https://adventofcode.com/{year}/day/{day}">Day {day}</a>'
        lines.append(table_row([puzzle, *times, date_label(entries)]))
    lines.extend([table_row(["Total", *map(duration, totals), EMPTY]), "</table>",
                  "", "Times are shown as HH:MM:SS for each part separately.", END])
    return "\n".join(lines)


def read_records(section, year):
    records = {}
    rows = re.findall(r"<tr>(.*?)</tr>", section, re.S)
    for row in rows:
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        if (not cells and "<th " in row) or (cells and cells[0] == "Total"):
            continue
        if len(cells) != 4:
            raise ValueError("Check the four cells in each puzzle row.")
        match = re.fullmatch(r'<a href="https://adventofcode.com/(\d{4})/day/(\d+)">Day (\d+)</a>', cells[0])
        if not match or match[1] != year or match[2] != match[3]:
            raise ValueError("Check the year and day links. For a new year, copy just update_times.py.")
        day = int(match[2])
        if day in records:
            raise ValueError(f"Duplicate Day {day} row.")
        entries = records[day] = {}
        dates = cells[3].split("<br>")
        if len(dates) == 2:
            dates = [dates[0].removeprefix("P1: "), dates[1].removeprefix("P2: ")]
        elif len(dates) == 1:
            dates *= 2
        else:
            raise ValueError(f"Check the dates for Day {day}.")
        for part in (1, 2):
            if cells[part] != EMPTY:
                seconds = seconds_from_text(cells[part])
                solved_on = date.fromisoformat(dates[part - 1]).isoformat()
                entries[part] = (seconds, solved_on)
        if date_label(entries) != cells[3]:
            raise ValueError(f"Check the dates for Day {day}.")
    if set(records) != set(range(1, DAYS + 1)):
        raise ValueError("Check the number of puzzle rows and the DAYS setting.")
    return records


def ask_time(part):
    while True:
        try:
            return seconds_from_text(input(f"Part {part} time (minutes, MM:SS or H:MM:SS): "))
        except ValueError as error:
            print(error)


def main():
    year = FOLDER.name
    if not re.fullmatch(r"\d{4}", year):
        raise ValueError("Place this script inside a year folder such as 2026.")
    original = README.read_bytes() if README.exists() else None
    content = (original or b"").decode("utf-8")
    newline = "\r\n" if "\r\n" in content else "\n"
    if START in content or END in content:
        if content.count(START) != 1 or content.count(END) != 1 or content.index(END) < content.index(START):
            raise ValueError("Check the puzzle-times markers in README.md.")
        prefix, _, rest = content.partition(START)
        section, _, suffix = rest.partition(END)
        records = read_records(section, year)
    else:
        prefix = content + (newline * 2 if content else "")
        suffix = newline
        records = {}

    while True:
        raw = input(f"Puzzle day (1-{DAYS}): ").strip()
        if raw.isdecimal() and len(raw) <= 2 and 1 <= int(raw) <= DAYS:
            day = int(raw)
            break
        print(f"Enter a day from 1 to {DAYS}.")
    while True:
        choice = input("Parts solved (1, 2 or both): ").strip().lower().replace(" ", "")
        if choice in ("1", "2", "both", "1,2", "2,1"):
            break
        print("Enter 1, 2 or both.")
    parts = [int(choice)] if choice in ("1", "2") else [1, 2]
    entries = records.setdefault(day, {})
    existing = [f"Part {p} ({duration(entries[p][0])})" for p in parts if p in entries]
    if existing:
        answer = input(f"Replace {' and '.join(existing)} and keep the original solve date? (y/n): ")
        if answer.strip().lower() not in ("y", "yes"):
            print("Update cancelled.")
            return
    today = date.today().isoformat()
    for part in parts:
        solved_on = entries[part][1] if part in entries else today
        entries[part] = (ask_time(part), solved_on)
    latest = f"Day {day} Part " + " & ".join(map(str, parts))
    block = render(year, records, latest, today).replace("\n", newline)
    result = prefix + block + suffix
    with tempfile.NamedTemporaryFile(dir=FOLDER, delete=False) as temp:
        draft = Path(temp.name)
    try:
        draft.write_bytes(result.encode("utf-8"))
        if (README.read_bytes() if README.exists() else None) != original:
            raise ValueError("README.md changed during entry. Run the tracker again.")
        os.replace(draft, README)
    finally:
        draft.unlink(missing_ok=True)
    print(f"Saved {latest} in {year}/README.md")
    for part in parts:
        print(f"Part {part}: {duration(entries[part][0])}")
    print("Total time:", duration(sum(t for row in records.values() for t, _ in row.values())))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        raise SystemExit(f"ERROR: {error}")
    except (KeyboardInterrupt, EOFError):
        raise SystemExit("\nUpdate cancelled.")
