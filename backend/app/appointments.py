"""Termine aus einer Zusammenfassung als Kalenderdatei (.ics, RFC 5545).

Die Vorlage lässt das Modell Termine immer im selben Format unter „## Termine“ bzw. „## Appointments“ schreiben:
`- **Fr, 02.10.2026, 13:00** – Beschreibung` (englisch `- **Fri, 2026-10-02, 13:00** – …`), ohne Uhrzeit nur das
Datum. Daraus werden Kalendereinträge: mit Uhrzeit eine Stunde lang, ohne Uhrzeit ganztägig. Die Zeiten sind
„floating“ (ohne Zeitzone), der Kalender legt sie also in der Ortszeit des Geräts an."""

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

SECTIONS = {"termine", "appointments"}
LINE = re.compile(
    r"^\s*[-*]\s+\*\*[^*\d]*?(?P<date>\d{1,2}\.\d{1,2}\.\d{4}|\d{4}-\d{2}-\d{2})"
    r"(?:\s*,\s*(?P<time>\d{1,2}[:.]\d{2}))?[^*]*\*\*\s*(?:[–—-]\s*)?(?P<text>.*)$")
MAX_SUMMARY = 120


@dataclass
class Appointment:
    line: int  # Zeilennummer in der Zusammenfassung (0-basiert)
    day: date
    time: tuple[int, int] | None  # (Stunde, Minute) oder None = ganztägig
    text: str

    @property
    def start(self) -> datetime | date:
        return datetime(self.day.year, self.day.month, self.day.day, *self.time) if self.time else self.day


def _plain(text: str) -> str:
    """Markdown-Auszeichnung entfernen."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[*_`]", "", text).strip()


def _parse_date(value: str) -> date | None:
    try:
        if "-" in value:
            return date.fromisoformat(value)
        d, m, y = (int(x) for x in value.split("."))
        return date(y, m, d)
    except ValueError:
        return None


def find_appointments(markdown: str) -> list[Appointment]:
    """Termine aus dem Abschnitt „Termine“; andere Abschnitte und unlesbare Zeilen werden übergangen."""
    found: list[Appointment] = []
    in_section = False
    for i, line in enumerate(markdown.splitlines()):
        if line.startswith("## "):
            in_section = line[3:].strip().lower() in SECTIONS
            continue
        if not in_section:
            continue
        m = LINE.match(line)
        day = _parse_date(m["date"]) if m else None
        if not m or not day:
            continue
        time = None
        if m["time"]:
            hour, minute = (int(x) for x in re.split(r"[:.]", m["time"]))
            time = (hour, minute) if hour < 24 and minute < 60 else None
        found.append(Appointment(line=i, day=day, time=time, text=_plain(m["text"]) or "Termin"))
    return found


def short_title(text: str) -> str:
    """Kurzer Kalendertitel: bis zum ersten „;“ bzw. „(“ (Details stehen in der Beschreibung)."""
    title = re.split(r"\s*[;(]", text, maxsplit=1)[0].strip(" ,–-") or text
    return title if len(title) <= MAX_SUMMARY else title[:MAX_SUMMARY - 1].rstrip() + "…"


def _escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    """Zeilen nach RFC 5545 bei 75 Bytes umbrechen (Fortsetzung beginnt mit einem Leerzeichen)."""
    out, current = [], ""
    for char in line:
        if len((current + char).encode("utf-8")) > 75:
            out.append(current)
            current = " " + char
        else:
            current += char
    out.append(current)
    return "\r\n".join(out)


def _stamp(value: datetime | date) -> str:
    return value.strftime("%Y%m%dT%H%M%S") if isinstance(value, datetime) else value.strftime("%Y%m%d")


def to_ics(appointments: list[Appointment], source: str, uid: str, hours: float = 1.0) -> bytes:
    """Kalenderdatei mit allen Terminen. `source` (z. B. Titel der Aufnahme) steht in der Beschreibung,
    `uid` macht die Einträge eindeutig (ein erneuter Import aktualisiert statt zu verdoppeln)."""
    now = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//WhisperNotes//Appointments//EN", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH"]
    for n, a in enumerate(appointments, 1):
        start = a.start
        if isinstance(start, datetime):
            span = [f"DTSTART:{_stamp(start)}", f"DTEND:{_stamp(start + timedelta(hours=hours))}"]
        else:
            span = [f"DTSTART;VALUE=DATE:{_stamp(start)}", f"DTEND;VALUE=DATE:{_stamp(start + timedelta(days=1))}"]
        title = short_title(a.text)
        lines += ["BEGIN:VEVENT", f"UID:{uid}-{n}@whispernotes", f"DTSTAMP:{now}", *span,
                  f"SUMMARY:{_escape(title)}", f"DESCRIPTION:{_escape(a.text + chr(10) + chr(10) + source)}",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return ("\r\n".join(_fold(line) for line in lines) + "\r\n").encode("utf-8")
