"""Markdown-Dokumente (Zusammenfassung, Transkript, Recaps) als PDF – für Geräte, die Markdown schlecht öffnen.

Gesetzt mit fpdf2 (LGPL, reines Python) und einem eigenen Layout statt fpdf2s HTML-Modus: Kopf mit Dokumentart
und Titel, Abschnitte mit Linie, Listen mit hängendem Einzug und Kästchen, Tabellen, Transkript mit
Zeitstempel-Spalte und einer Farbe je Person. Verarbeitet wird das Markdown, das WhisperNotes selbst schreibt
(Überschriften, Absätze, Listen, Zitate, Tabellen, Trennlinien, **fett**, *kursiv*, `Code`, Links); Unbekanntes
erscheint als normaler Absatz.

Für Umlaute, Anführungszeichen und Symbole braucht es eine Unicode-Schrift: DejaVu Sans (im Docker-Image über
fonts-dejavu-core, unter Linux meist vorhanden). Fehlt sie, wird mit Helvetica gesetzt und Zeichen außerhalb von
Latin-1 werden ersetzt."""

import re
from pathlib import Path

from fpdf import FPDF
from fpdf.fonts import FontFace

from .appointments import find_appointments, to_ics

FONT_DIRS = [Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/dejavu"),
             Path("/usr/share/fonts/TTF"), Path("/Library/Fonts"), Path.home() / "Library/Fonts",
             Path("C:/Windows/Fonts")]
FONT_FILES = {"": "DejaVuSans.ttf", "B": "DejaVuSans-Bold.ttf", "I": "DejaVuSans-Oblique.ttf",
              "BI": "DejaVuSans-BoldOblique.ttf"}
FAMILY = "DejaVu"

# Farben wie im Dashboard
ACCENT = (79, 70, 229)
TEXT = (31, 41, 55)
MUTED = (107, 114, 128)
RULE = (226, 232, 240)
SOFT = (243, 244, 246)
SPEAKER_COLORS = [(79, 70, 229), (5, 150, 105), (194, 65, 12), (190, 24, 93), (37, 99, 235), (124, 58, 237),
                  (185, 28, 28), (15, 118, 110)]

BODY = 10  # pt
LINE = 5.0  # mm Zeilenhöhe im Fließtext
MARGIN = 20  # mm

# Ersatz, falls nur die eingebaute Schrift (Latin-1) verfügbar ist
LATIN1 = str.maketrans({"„": '"', "“": '"', "”": '"', "‚": "'", "‘": "'", "’": "'", "–": "-", "—": "-",
                        "…": "...", "•": "-", "→": "->", "←": "<-", "·": "-", "\u00a0": " ", "\u202f": " "})

HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
UTTERANCE = re.compile(r"^\*\*\[(\d{1,2}:\d{2}(?::\d{2})?)\]\s*(.+?):\*\*\s*(.*)$")
RULE_LINE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")


def find_fonts() -> dict[str, Path] | None:
    """DejaVu Sans in den üblichen Ordnern; nur verwendbar, wenn mindestens Normal und Fett da sind."""
    for folder in FONT_DIRS:
        found = {style: folder / name for style, name in FONT_FILES.items() if (folder / name).is_file()}
        if "" in found and "B" in found:
            return found
    return None


class _Document(FPDF):
    def __init__(self, title: str, family: str):
        super().__init__(format="A4")
        self.doc_title = title
        self.family = family

    def footer(self) -> None:
        self.set_draw_color(*RULE)
        self.set_line_width(0.2)
        self.line(self.l_margin, self.h - 13, self.w - self.r_margin, self.h - 13)
        self.set_xy(self.l_margin, self.h - 12)
        self.set_font(self.family, size=7.5)
        self.set_text_color(*MUTED)
        width = self.w - self.l_margin - self.r_margin
        self.cell(width * 0.75, 5, self.doc_title)
        self.cell(width * 0.25, 5, f"{self.page_no()} / {{nb}}", align="R")


class _Renderer:
    def __init__(self, pdf: _Document, unicode: bool):
        self.pdf = pdf
        self.family = pdf.family
        self.unicode = unicode
        self.speakers: dict[str, tuple[int, int, int]] = {}
        self.first_heading = True
        self.in_dialogue = False

    # ---------------------------------------------------------------- Hilfen

    @property
    def width(self) -> float:
        return self.pdf.w - self.pdf.l_margin - self.pdf.r_margin

    def plain(self, text: str) -> str:
        """Text ohne Markdown-Auszeichnung (für Überschriften, Zeitstempel, Tabellenköpfe)."""
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"(\*\*|__|\*|_(?=\S)|`)", "", text)
        return self.safe(text)

    def inline(self, text: str) -> str:
        """Markdown-Auszeichnung in fpdf2s Schreibweise: **fett** bleibt, *kursiv* wird __kursiv__."""
        text = text.replace("--", "–").replace("~~", "~").replace("__", "**")
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"`([^`]*)`", r"\1", text)
        text = re.sub(r"(?<![*\w])\*(?!\*)(\S(?:.*?\S)?)\*(?!\*)", r"__\1__", text)
        text = re.sub(r"(?<![\w_])_(\S(?:.*?\S)?)_(?![\w_])", r"__\1__", text)
        return self.safe(text)

    def safe(self, text: str) -> str:
        if self.unicode:
            return text
        return text.translate(LATIN1).encode("latin-1", "replace").decode("latin-1")

    def font(self, size: float = BODY, style: str = "", color=TEXT) -> None:
        self.pdf.set_font(self.family, style, size)
        self.pdf.set_text_color(*color)

    def space(self, mm: float) -> None:
        if self.pdf.get_y() > self.pdf.t_margin + 0.5:  # oben auf einer Seite kein Abstand
            self.pdf.ln(mm)

    def keep(self, mm: float) -> None:
        """Neue Seite, wenn weniger als `mm` Platz bleibt – Überschriften nie allein unten auf der Seite."""
        if self.pdf.get_y() + mm > self.pdf.page_break_trigger:
            self.pdf.add_page()

    # ---------------------------------------------------------------- Blöcke

    def heading(self, level: int, text: str) -> None:
        pdf = self.pdf
        if level == 1 and self.first_heading:
            self.first_heading = False
            kind, _, title = text.partition(": ")
            if not title:
                kind, title = "WhisperNotes", text
            self.font(8, "B", ACCENT)
            pdf.set_char_spacing(0.6)
            pdf.cell(0, 4, self.plain(kind).upper(), new_x="LMARGIN", new_y="NEXT")
            pdf.set_char_spacing(0)
            pdf.ln(1.5)
            self.font(19, "B", TEXT)
            pdf.multi_cell(0, 8.5, self.plain(title), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
            pdf.set_fill_color(*ACCENT)
            pdf.rect(pdf.l_margin, pdf.get_y(), 16, 0.9, style="F")
            pdf.ln(5)
            return
        if level <= 2:
            self.space(6)
            self.keep(22)
            self.font(13.5, "B", TEXT)
            pdf.multi_cell(0, 6.5, self.plain(text), new_x="LMARGIN", new_y="NEXT")
            pdf.set_draw_color(*RULE)
            pdf.set_line_width(0.3)
            pdf.line(pdf.l_margin, pdf.get_y() + 1, pdf.w - pdf.r_margin, pdf.get_y() + 1)
            pdf.ln(3.5)
        elif level == 3:
            self.space(3.5)
            self.keep(16)
            self.font(11, "B", ACCENT)
            pdf.multi_cell(0, 5.5, self.plain(text), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        else:
            self.space(2.5)
            self.keep(12)
            self.font(BODY, "B", TEXT)
            pdf.multi_cell(0, LINE, self.plain(text), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(0.5)

    def paragraph(self, text: str) -> None:
        self.font()
        self.pdf.multi_cell(0, LINE, self.inline(text), markdown=True, align="L", new_x="LMARGIN", new_y="NEXT")
        self.pdf.ln(2.5)

    def quote(self, text: str) -> None:
        """Zitat – bei WhisperNotes die Infozeile (Aufnahmedatum, Modell) unter dem Titel: grauer Kasten."""
        pdf = self.pdf
        self.font(8.5, "", MUTED)
        pdf.set_fill_color(*SOFT)
        pdf.multi_cell(0, 4.4, self.inline(text), markdown=True, align="L", fill=True, padding=(2.2, 3.5),
                       new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

    def rule(self) -> None:
        pdf = self.pdf
        self.space(2)
        pdf.set_draw_color(*RULE)
        pdf.set_line_width(0.3)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(4)

    def item(self, level: int, marker: str, text: str, link=None) -> None:
        """Listenpunkt mit hängendem Einzug. Mit `link(x, y, w, h)` wird der fette Anfang (das Datum eines
        Termins) als Link gesetzt – `link` legt die Kalenderdatei genau über diese Fläche."""
        pdf = self.pdf
        x = pdf.l_margin + 1.5 + level * 6
        indent = x + 5
        check = re.match(r"^\[([ xX])\]\s+(.*)$", text)
        if check:
            text = check[2]
        self.font()
        content = self.inline(text)
        height = pdf.multi_cell(pdf.w - pdf.r_margin - indent, LINE, content, markdown=True, align="L",
                                dry_run=True, output="HEIGHT")
        self.keep(min(height, 40) + 1)  # kurze Punkte nie über einen Seitenumbruch zerreißen
        y = pdf.get_y()
        if check:  # Aufgabe: Kästchen
            pdf.set_draw_color(*MUTED)
            pdf.set_line_width(0.3)
            pdf.rect(x, y + 1.1, 3, 3)
            if check[1] != " ":
                pdf.set_draw_color(*ACCENT)
                pdf.set_line_width(0.5)
                pdf.line(x + 0.6, y + 2.6, x + 1.3, y + 3.4)
                pdf.line(x + 1.3, y + 3.4, x + 2.6, y + 1.6)
        elif marker[0].isdigit():
            self.font(BODY, "B", ACCENT)
            pdf.set_xy(x - 1.5, y)
            pdf.cell(5, LINE, marker)
        else:
            pdf.set_fill_color(*ACCENT)
            pdf.ellipse(x + 0.6, y + 1.9, 1.5, 1.5, style="F")
        head = re.match(r"^\*\*(.+?)\*\*(.*)$", text) if link else None
        if head:  # Termin: Datum als Link, Rest normal (fließend umbrochen am Einzug)
            left = pdf.l_margin
            pdf.set_left_margin(indent)
            pdf.set_xy(indent, y)
            label = self.plain(head[1])
            self.font(BODY, "BU", ACCENT)
            link(indent, y, pdf.get_string_width(label) + 2 * pdf.c_margin, LINE)
            pdf.write(LINE, label)
            self.font()
            pdf.write(LINE, self.plain(head[2]))
            pdf.set_left_margin(left)
            pdf.ln(LINE + 1.2)
            return
        self.font()
        pdf.set_xy(indent, y)
        pdf.multi_cell(pdf.w - pdf.r_margin - indent, LINE, content, markdown=True, align="L",
                       new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.2)

    def table(self, rows: list[list[str]]) -> None:
        pdf = self.pdf
        self.font(9)
        pdf.set_draw_color(*RULE)
        pdf.set_line_width(0.2)
        with pdf.table(text_align="LEFT", line_height=4.8, padding=(1.5, 2), borders_layout="HORIZONTAL_LINES",
                       headings_style=FontFace(emphasis="BOLD", color=TEXT, fill_color=SOFT),
                       markdown=True) as table:
            for i, cells in enumerate(rows):
                row = table.row()
                for cell in cells:
                    row.cell(self.plain(cell) if i == 0 else self.inline(cell))
        pdf.ln(3)

    def utterance(self, stamp: str, name: str, text: str) -> None:
        """Transkriptzeile: Zeitstempel klein in einer Spalte, Name in der Farbe der Person, dann der Text."""
        pdf = self.pdf
        color = self.speakers.setdefault(name, SPEAKER_COLORS[len(self.speakers) % len(SPEAKER_COLORS)])
        if not self.in_dialogue:  # Abstand und Linie zwischen Angaben und Gespräch
            self.in_dialogue = True
            self.rule()
        self.keep(LINE + 1)
        left = pdf.l_margin
        y = pdf.get_y()
        self.font(7.5, "", MUTED)
        pdf.set_xy(left, y + 0.4)
        pdf.cell(16, LINE - 0.4, stamp)
        pdf.set_left_margin(left + 17)
        pdf.set_xy(left + 17, y)
        self.font(BODY, "B", color)
        pdf.write(LINE, self.plain(name) + "  ")
        self.font()
        pdf.write(LINE, self.plain(text))
        pdf.set_left_margin(left)
        pdf.ln(LINE + 1.4)

    # ---------------------------------------------------------------- Ablauf

    def render(self, text: str, link_for=None) -> None:
        """Markdown blockweise setzen. `link_for(Zeilennummer)` liefert für Termin-Zeilen die Link-Funktion
        (siehe `item`), sonst None."""
        lines = text.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not stripped:
                i += 1
                continue
            if m := HEADING.match(stripped):
                self.heading(len(m[1]), m[2])
                i += 1
            elif stripped.startswith(">"):
                block = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    block.append(lines[i].strip().lstrip(">").strip())
                    i += 1
                self.quote(" ".join(block))
            elif RULE_LINE.match(stripped):
                self.rule()
                i += 1
            elif stripped.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                        rows.append(cells)
                    i += 1
                if rows:
                    width = max(len(r) for r in rows)
                    self.table([r + [""] * (width - len(r)) for r in rows])
            elif m := UTTERANCE.match(stripped):
                self.utterance(m[1], m[2], m[3])
                i += 1
            elif m := ITEM.match(line):
                start = i
                level = min(len(m[1].expandtabs(4)) // 2, 4)
                parts = [m[3]]
                i += 1
                while i < len(lines) and lines[i].strip() and lines[i].startswith((" ", "\t")) \
                        and not ITEM.match(lines[i]) and not HEADING.match(lines[i].strip()):
                    parts.append(lines[i].strip())  # Fortsetzungszeile
                    i += 1
                self.item(level, m[2], " ".join(parts), link=link_for(start) if link_for else None)
            else:
                block = []
                while i < len(lines) and lines[i].strip() and not HEADING.match(lines[i].strip()) \
                        and not ITEM.match(lines[i]) and not lines[i].strip().startswith((">", "|")) \
                        and not UTTERANCE.match(lines[i].strip()):
                    block.append(lines[i].strip())
                    i += 1
                if block:
                    self.paragraph(" ".join(block))
                else:  # sollte nicht vorkommen – nie hängen bleiben
                    self.paragraph(stripped)
                    i += 1


def markdown_to_pdf(text: str, title: str, calendar: str | None = None, uid: str = "doc") -> bytes:
    """Ein Markdown-Dokument als PDF (A4, Seitenzahlen, Titel in den Metadaten).

    Mit `calendar` (Text für die Terminbeschreibung, z. B. „Aus WhisperNotes: Montagsrunde“) wird bei jedem Termin
    im Abschnitt „Termine“ das Datum zum Link auf eine eingebettete .ics-Datei (unsichtbare Anhang-Markierung über
    dem Datum), und alle Termine liegen zusätzlich als termine.ics in den Anhängen des PDFs – das funktioniert
    ohne Zugriff auf WhisperNotes, in PDF-Viewern, die Anhänge öffnen können."""
    fonts = find_fonts()
    family = FAMILY if fonts else "helvetica"
    pdf = _Document(title if fonts else title.translate(LATIN1).encode("latin-1", "replace").decode("latin-1"),
                    family)
    if fonts:
        for style, path in fonts.items():
            pdf.add_font(FAMILY, style, str(path))
        for style in ("I", "BI"):  # ohne Kursivschnitt (fonts-dejavu-core hat keinen): normal bzw. fett
            if style not in fonts:
                pdf.add_font(FAMILY, style, str(fonts["B" if style == "BI" else ""]))
    pdf.set_title(title)
    pdf.set_creator("WhisperNotes")
    pdf.set_margins(MARGIN, 18, MARGIN)
    pdf.set_auto_page_break(True, margin=20)
    pdf.add_page()
    renderer = _Renderer(pdf, unicode=bool(fonts))

    appointments = {a.line: a for a in find_appointments(text)} if calendar is not None else {}

    def link_for(line: int):
        appointment = appointments.get(line)
        if appointment is None:
            return None

        def link(x: float, y: float, w: float, h: float) -> None:
            pdf.file_attachment_annotation(None, x=x, y=y, w=w, h=h, appearance="HIDDEN",
                                           bytes=to_ics([appointment], calendar, f"{uid}-{line}"),
                                           basename=f"termin-{appointment.day.isoformat()}.ics",
                                           desc=appointment.text[:100], mime_type="text/calendar")
        return link

    renderer.render(text, link_for=link_for if appointments else None)
    if appointments:
        pdf.embed_file(bytes=to_ics(list(appointments.values()), calendar, uid), basename="termine.ics",
                       mime_type="text/calendar", desc="Termine / appointments")
    return bytes(pdf.output())

