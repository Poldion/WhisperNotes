"""PDF-Downloads: Zusammenfassung, Transkript und Zusatzdokumente."""

from datetime import datetime

from fastapi.testclient import TestClient

from app import pdf
from app.jobs import Job, JobStatus
from app.main import create_app

SUMMARY = """# Zusammenfassung: Montagsrunde

> Aufnahme vom Mo, 07.12.2026 · erstellt mit `m`

## Themen
### Kino
- Preise: Loge 14 €, Sofa 18 € – „Komfortsitze“ <ohne Tag>
- **Stand:** offen

## Offene Aufgaben
- [ ] **Anna** – Tickets buchen
- [x] Erledigtes

| Wer | Was |
|---|---|
| Ben | Brot |
"""


def test_markdown_to_pdf_with_unicode_font():
    # auch Sonderzeichen in `Code` und Codeblöcken (Courier könnte nur Latin-1)
    data = pdf.markdown_to_pdf(SUMMARY + "\nModell `größer „neu“`\n\n    Zeile → mit Pfeil\n", "Montagsrunde – 07.12.2026")
    assert data.startswith(b"%PDF") and len(data) > 1000


def test_markdown_to_pdf_without_unicode_font(monkeypatch):
    """Ohne DejaVu: eingebaute Schrift, Zeichen außerhalb von Latin-1 werden ersetzt statt abzubrechen."""
    monkeypatch.setattr(pdf, "find_fonts", lambda: None)
    data = pdf.markdown_to_pdf(SUMMARY + "\n追踪 ☐ → `größer „neu“`", "Montagsrunde – 07.12.2026")
    assert data.startswith(b"%PDF")


def test_pdf_downloads(settings):
    with TestClient(create_app(settings)) as client:
        jobs = client.app.state.jobs
        job = Job(id="abc123def456", filename="runde.ogg", source_file="runde.ogg",
                  created_at=datetime.now().isoformat(timespec="seconds"), status=JobStatus.DONE, title="Montagsrunde", has_summary=True, has_transcript=True,
                  extra_docs=["lore"])
        jobs.jobs[job.id] = job
        jobs.job_dir(job.id).mkdir(parents=True)
        jobs.summary_path(job).write_text(SUMMARY, encoding="utf-8")
        jobs.transcript_path(job, "md").write_text("**[00:00:01] Anna:** Hallo <da>.\n", encoding="utf-8")
        jobs.document_path(job, "lore").write_text("## Welt\n- Nichts Neues", encoding="utf-8")

        for url, name in [(f"/api/jobs/{job.id}/summary?format=pdf", "Montagsrunde_zusammenfassung.pdf"),
                          (f"/api/jobs/{job.id}/transcript?format=pdf", "Montagsrunde_transkript.pdf"),
                          (f"/api/jobs/{job.id}/documents/lore?format=pdf", "Montagsrunde_")]:
            r = client.get(url)
            assert r.status_code == 200, url
            assert r.headers["content-type"] == "application/pdf" and r.content.startswith(b"%PDF")
            assert name in r.headers["content-disposition"]
        # Kalenderdatei: SUMMARY hat keinen Abschnitt „Termine“ → 404; mit Termin → .ics
        assert job.appointments == 0 and client.get(f"/api/jobs/{job.id}/calendar.ics").status_code == 404
        jobs.summary_path(job).write_text(SUMMARY + "\n## Termine\n- **Mo, 07.12.2026, 19:00** – Kino\n",
                                          encoding="utf-8")
        r = client.get(f"/api/jobs/{job.id}/calendar.ics")
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/calendar")
        assert "SUMMARY:Kino" in r.text and "Montagsrunde_termine.ics" in r.headers["content-disposition"]
        assert b"termine.ics" in client.get(f"/api/jobs/{job.id}/summary?format=pdf").content
        jobs.summary_path(job).write_text(SUMMARY, encoding="utf-8")
        # Markdown bleibt der Standard
        assert client.get(f"/api/jobs/{job.id}/summary").text == SUMMARY
        assert client.get(f"/api/jobs/{job.id}/summary?format=doc").status_code == 422
