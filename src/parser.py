from dataclasses import dataclass


@dataclass
class Session:
    day: str
    topic: str
    marks: dict[str, str]


@dataclass
class AttendanceSheet:
    students: list[str]
    sessions: list[Session]


def parse(raw: dict) -> AttendanceSheet:
    students = raw["students"]
    sessions = [
        Session(day=s["day"], topic=s["topic"], marks=s["marks"])
        for s in raw["sessions"]
    ]
    return AttendanceSheet(students=students, sessions=sessions)
