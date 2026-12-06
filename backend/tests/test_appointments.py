"""Termine aus Zusammenfassungen als Kalenderdatei (.ics) und im PDF."""

from datetime import date, datetime

from app.appointments import find_appointments, short_title, to_ics
from app.pdf import markdown_to_pdf

SUMMARY = """# Zusammenfassung: Runde

## Termine
- **Fr, 11.12.2026, 20:00** – Kino in Musterstadt; Anna, Ben
- **So, 27.12.2026** – Spieleabend bei Anna (ab Mittag)
- **Freitag, 20:00 Uhr (Datum unklar)** – irgendwann
- **Do, 31.12.2026, 25:00** – kaputte Uhrzeit wird ganztägig

## Offene Aufgaben
- **Mo, 07.12.2026** – kein Termin, falscher Abschnitt
"""

ENGLISH = """## Appointments
- **Fri, 2026-12-11, 8.30** – Cinema, with a very long description that goes on and on and on, far beyond what fits into a calendar title line, really, truly
"""


def test_find_appointments_only_from_section_with_date():
    found = find_appointments(SUMMARY)
    assert [(a.start, a.text) for a in found] == [
        (datetime(2026, 12, 11, 20, 0), "Kino in Musterstadt; Anna, Ben"),
        (date(2026, 12, 27), "Spieleabend bei Anna (ab Mittag)"),
        (date(2026, 12, 31), "kaputte Uhrzeit wird ganztägig"),
    ]
    english = find_appointments(ENGLISH)
    assert english[0].start == datetime(2026, 12, 11, 8, 30)


def test_ics_events_escaping_and_folding():
    ics = to_ics(find_appointments(SUMMARY), "Aus WhisperNotes: Runde", "job1").decode("utf-8")
    assert ics.startswith("BEGIN:VCALENDAR\r\n") and ics.endswith("END:VCALENDAR\r\n")
    assert ics.count("BEGIN:VEVENT") == 3
    assert "DTSTART:20261211T200000\r\nDTEND:20261211T210000" in ics  # eine Stunde
    assert "DTSTART;VALUE=DATE:20261227\r\nDTEND;VALUE=DATE:20261228" in ics  # ganztägig
    assert "SUMMARY:Kino in Musterstadt\r\n" in ics and "SUMMARY:Spieleabend bei Anna\r\n" in ics
    assert "UID:job1-1@whispernotes" in ics
    assert "Kino in Musterstadt\; Anna\\, Ben" in ics  # Sonderzeichen maskiert
    assert all(len(line.encode()) <= 75 for line in ics.split("\r\n"))
    long = to_ics(find_appointments(ENGLISH), "x", "j").decode()
    assert len(short_title(find_appointments(ENGLISH)[0].text)) <= 120 and "…" in long.replace("\r\n ", "")


def test_pdf_embeds_calendar_files():
    data = markdown_to_pdf(SUMMARY, "Runde", calendar="Aus WhisperNotes: Runde", uid="job1")
    assert data.count(b"/Subtype /FileAttachment") + data.count(b"/Subtype/FileAttachment") == 3
    assert b"termine.ics" in data
    plain = markdown_to_pdf(SUMMARY, "Runde")  # ohne `calendar`: keine Anhänge (z. B. Transkript)
    assert b"FileAttachment" not in plain and b"termine.ics" not in plain
