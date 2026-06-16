import csv
import sys

from tabulate import tabulate

from src.parser import AttendanceSheet


def calculate(sheet: AttendanceSheet) -> dict[str, dict]:
    results = {name: {"present": 0, "total": 0} for name in sheet.students}
    for session in sheet.sessions:
        for name in sheet.students:
            mark = session.marks.get(name, "absent")
            results[name]["total"] += 1
            if mark == "present":
                results[name]["present"] += 1
    for name, data in results.items():
        total = data["total"]
        data["percentage"] = round(data["present"] / total * 100, 1) if total else 0.0
    return results


def merge(base: dict[str, dict], incoming: dict[str, dict]) -> dict[str, dict]:
    for name, data in incoming.items():
        if name in base:
            base[name]["present"] += data["present"]
            base[name]["total"] += data["total"]
        else:
            base[name] = dict(data)
    for name, data in base.items():
        total = data["total"]
        data["percentage"] = round(data["present"] / total * 100, 1) if total else 0.0
    return base


def print_report(results: dict[str, dict]) -> None:
    rows = [
        [name, d["present"], d["total"], f"{d['percentage']}%"]
        for name, d in sorted(results.items())
    ]
    print(tabulate(rows, headers=["Student", "Present", "Total", "Attendance"], tablefmt="github"))


def export_csv(results: dict[str, dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Student", "Present", "Total", "Attendance%"])
        for name, d in sorted(results.items()):
            writer.writerow([name, d["present"], d["total"], d["percentage"]])
    print(f"CSV saved to {path}", file=sys.stderr)
