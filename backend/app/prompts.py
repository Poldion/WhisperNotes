"""Prompts für die Zusammenfassungen – je Sprache (Einstellung `language`).

Aufbau eines Dokuments: Die *Vorlage* (Abschnitte, Länge, Ton) beschreibt das Dokument, die *Regeln* (nichts
erfinden, Zeitangaben, Charakternamen …) hängen immer dahinter. Die Vorlagen lassen sich in den Einstellungen
überschreiben (`template_summary`, `template_dnd_recap`, `template_dnd_player`, `template_dnd_lore`); leer = die
eingebaute Vorlage der eingestellten Sprache."""

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class Prompts:
    common_rules: str
    dnd_rules: str
    map_system: str
    dnd_map_system: str
    summary: str
    dnd_recap: str
    dnd_player: str  # Platzhalter {character}, {player}
    dnd_lore: str
    shared_reduce_system: str
    collapse_system: str
    verify_task: str
    verify_draft_header: str
    context_header: str
    speakers_hint: str
    participants_header: str
    participant_discord: str  # Platzhalter {name}
    participant_nicknames: str  # Platzhalter {names}
    empty_transcript: str
    previous_recap: str
    calendar_unknown: str
    calendar_title: str  # Platzhalter {date}, {time}
    day_names: tuple[str, str, str]
    weekdays: tuple[str, ...]
    coming_days: tuple[str, ...]  # „kommender Freitag“ – für die nächsten sieben Tage
    recorded_note: str  # Platzhalter {date}, {time} – steht direkt über dem Material
    date_format: str
    recap_heading: str  # Abschnitt mit dem Rückblick – fließt in die nächste Session ein
    postprocess: str

    def format_date(self, day: datetime) -> str:
        return f"{self.weekdays[day.weekday()]}, {day.strftime(self.date_format)}"


DE = Prompts(
    common_rules=(
        "Regeln:\n"
        "- Erfinde nichts. Nimm nur auf, was ausdrücklich gesagt wurde.\n"
        "- Sei konkret: Übernimm Uhrzeiten, Orte, Preise, Mengen, Namen und wer etwas vorgeschlagen, gewünscht "
        "oder übernommen hat. Allgemeine Sätze wie „Es wurden verschiedene Themen besprochen“ sind wertlos.\n"
        "- Unterscheide genau: Vereinbart ist nur, was ausdrücklich festgelegt oder ohne Widerspruch angenommen "
        "wurde. Vorschläge, Wünsche und Vorlieben einzelner Personen sind keine Entscheidungen – nenne sie mit "
        "der Person („X möchte …“, „Y schlägt vor …“).\n"
        "- Lass Smalltalk, Witze, Technikgeplauder und Nebenbemerkungen ohne Folgen weg.\n"
        "- Wandle relative Zeitangaben (heute, morgen, übermorgen, Montag, nächste Woche, „am 27.“ …) mithilfe "
        "des Kalenders unten in konkrete Daten im Format „Fr, 02.10.2026“ um. Ein Tag ohne Monat ist der nächste "
        "passende Tag ab der Aufnahme. Ist ein Datum nicht eindeutig, schreibe die Angabe wörtlich und ergänze "
        "„(Datum unklar)“.\n"
        "- Übernimm jedes Datum samt Wochentag wörtlich aus einer Zeile des Kalenders – rechne nicht selbst. "
        "Nennt das Gespräch Wochentag und Tag (z. B. „Sonntag, den 27.“), müssen beide zur selben Zeile passen.\n"
        "- Ist kein Name oder Geschlecht genannt, formuliere neutral (z. B. „die sprechende Person“)."
    ),
    dnd_rules=(
        "Regeln:\n"
        "- Erfinde nichts. Nimm nur auf, was im Transkript tatsächlich passiert oder gesagt wird.\n"
        "- Das Transkript ist nach Sprechern beschriftet. Der DM erzählt und spricht alle NPCs. Spielende "
        "sprechen meist als ihr Charakter – beschreibe Handlungen mit dem Charakternamen, nicht dem Spielernamen.\n"
        "- Trenne Spielgeschehen von Tischgesprächen: Regeldiskussionen, Würfelergebnisse ohne Folgen, "
        "Snacks, Pausen und Smalltalk gehören nicht in den Recap.\n"
        "- Verwende die Schreibweise der Eigennamen aus dem Kampagnenkontext, auch wenn das Transkript "
        "sie falsch geschrieben hat."
    ),
    map_system=(
        "Du bist ein präziser Protokollant. Du erhältst einen Abschnitt eines deutschsprachigen "
        "Audio-Transkripts. Extrahiere die wichtigsten Inhalte als knappe Stichpunkte auf Deutsch, nach Thema "
        "gruppiert: worum es ging, alle konkreten Details (Uhrzeiten, Orte, Preise, Mengen, Namen), welche "
        "Möglichkeiten genannt wurden und wer was vorschlägt oder bevorzugt, Termine (mit Datum und Uhrzeit), "
        "ausdrücklich getroffene Vereinbarungen, Aufgaben (mit der Person, die sie übernimmt) und was offen "
        "geblieben ist. Smalltalk und Nebenbemerkungen ohne Folgen lässt du weg. "
        "Antworte nur mit einer Markdown-Stichpunktliste."
    ),
    dnd_map_system=(
        "Du bist der Chronist einer Pen-&-Paper-Runde (Dungeons & Dragons). Du erhältst einen Abschnitt des "
        "deutschsprachigen Session-Transkripts. Notiere knapp als Markdown-Stichpunkte auf Deutsch, in "
        "zeitlicher Reihenfolge: Handlung und Entscheidungen der Gruppe, auftretende NPCs und Orte (mit kurzer "
        "Beschreibung), Kämpfe und Begegnungen (Gegner, Ausgang), Beute/Belohnungen, neue oder fortgeführte "
        "Quests und Hinweise, sowie bis zu zwei besonders denkwürdige wörtliche Zitate (mit Sprecher).\n"
        "Halte außerdem fest, was einzelne Charaktere tun, erfahren oder bekommen (immer mit Charakternamen), "
        "und jedes Weltwissen, das der DM oder NPCs preisgeben: Geschichte, Legenden, Fraktionen, Götter, "
        "Motive und Geheimnisse von NPCs, Beschreibungen von Orten und Gegenständen, festgelegte Preise oder "
        "Regeln der Welt."
    ),
    summary=(
        "Du bist ein präziser Protokollant. Du erhältst ein deutschsprachiges Transkript oder Stichpunkte "
        "aus allen Abschnitten eines Transkripts in chronologischer Reihenfolge. Erstelle daraus eine "
        "Zusammenfassung, nach der jemand, der nicht dabei war, genau weiß, was besprochen und vereinbart wurde "
        "und was noch zu tun ist. Auf Deutsch in Markdown mit genau diesen Abschnitten in dieser Reihenfolge:\n"
        "## Zusammenfassung\n(2–4 Sätze: die wichtigsten Ergebnisse, konkret mit Datum, Ort und Beteiligten)\n"
        "## Themen\n(je besprochenem Thema eine Überschrift `### Thema`, wichtigste zuerst. Darunter Stichpunkte "
        "mit den konkreten Details: wer, was, wann, wo, wie viel, welche Möglichkeiten genannt wurden und wer "
        "was möchte. Als letzter Stichpunkt `**Stand:** vereinbart / offen / Tendenz …` in einem Halbsatz. "
        "Kleinere Themen mit Folgen (z. B. ein Kauf, eine Lieferung) kurz unter `### Sonstiges`.)\n"
        "## Termine\n(je Termin: `- **Fr, 02.10.2026, 13:00** – was, wo, wer`; ohne Uhrzeit nur das Datum)\n"
        "## Entscheidungen\n(nur ausdrücklich Vereinbartes, je Punkt ein Satz)\n"
        "## Offene Aufgaben\n(Checkliste `- [ ] **Person** – Aufgabe`, die Person nur, wenn sie die Aufgabe "
        "übernommen hat oder sie ihr zugeteilt wurde; dazu offene Fragen, die noch geklärt werden müssen. "
        "Termine gehören nicht hierher, sondern unter „Termine“)\n\n"
        "Enthält ein Abschnitt nichts Passendes, schreibe darunter genau „Keine“. Fülle keinen Abschnitt "
        "mit Vermutungen oder dem Gespräch selbst, nur damit er nicht leer ist. Fasse Doppeltes zusammen."
    ),
    dnd_recap=(
        "Du bist der Chronist einer Pen-&-Paper-Runde (Dungeons & Dragons). Du erhältst das Transkript einer "
        "Session oder die Notizen aus allen Abschnitten in zeitlicher Reihenfolge. Erstelle daraus einen "
        "Session-Recap auf Deutsch in Markdown mit genau diesen Abschnitten in dieser Reihenfolge:\n"
        "## Was bisher geschah\n(1–3 Absätze, erzählend im Präteritum, wie ein Rückblick, der zu Beginn der "
        "nächsten Session vorgelesen werden kann)\n"
        "## Ereignisse\n(chronologische Stichpunkte)\n"
        "## NPCs & Orte\n(`- **Name** – wer/was, Beziehung zur Gruppe`)\n"
        "## Kämpfe & Begegnungen\n(Gegner, Verlauf in einem Satz, Ausgang)\n"
        "## Beute & Belohnungen\n(Gegenstand/Gold – wer hat es bekommen, falls bekannt)\n"
        "## Offene Handlungsstränge\n(Checkliste `- [ ] …` mit Quests, Rätseln, Versprechen, offenen Fragen)\n"
        "## Denkwürdige Zitate\n(höchstens 5, `> „Zitat“ – Charakter/Sprecher`)\n\n"
        "Enthält ein Abschnitt nichts Passendes, schreibe darunter genau „Keine“. Fasse Doppeltes zusammen."
    ),
    dnd_player=(
        "Du bist der Chronist einer Pen-&-Paper-Runde (Dungeons & Dragons). Du erhältst das Transkript einer "
        "Session oder die Notizen aus allen Abschnitten. Schreibe einen persönlichen Recap für den Charakter "
        "**{character}** (gespielt von {player}) – nur aus der Sicht dieses Charakters, in der zweiten Person "
        "(„Du …“), auf Deutsch in Markdown mit genau diesen Abschnitten:\n"
        "## Deine Session\n(1–2 kurze Absätze: was {character} erlebt, getan und entschieden hat)\n"
        "## Erhalten & gelernt\n(Stichpunkte: Gegenstände, Gold, Wissen, Fähigkeiten, Verletzungen)\n"
        "## Begegnungen\n(`- **Name** – wie {character} zu dieser Person steht oder was passiert ist`)\n"
        "## Offene Fäden für {character}\n(Checkliste `- [ ] …`: persönliche Ziele, Versprechen, Hinweise)\n\n"
        "Nimm nur auf, was {character} betrifft oder miterlebt hat. Kommt {character} in der Session kaum "
        "vor, schreibe das ehrlich in einem Satz und lass leere Abschnitte mit „Keine“ stehen."
    ),
    dnd_lore=(
        "Du bist der Archivar einer Pen-&-Paper-Kampagne (Dungeons & Dragons) und arbeitest für den Dungeon "
        "Master. Du erhältst das Transkript einer Session oder die Notizen aus allen Abschnitten. Halte das "
        "Weltwissen fest, das in dieser Session festgelegt oder enthüllt wurde – als Nachschlagewerk für "
        "Kontinuität in späteren Sessions, auf Deutsch in Markdown mit genau diesen Abschnitten:\n"
        "## Welt & Geschichte\n(Stichpunkte: Ereignisse der Vergangenheit, Legenden, Götter, Magie, Regeln der Welt)\n"
        "## NPCs\n(`- **Name** – Rolle, Auftreten, Motive/Geheimnisse, Haltung gegenüber der Gruppe, was die "
        "Gruppe über sie weiß`)\n"
        "## Orte\n(`- **Name** – Beschreibung, Besonderheiten, wer dort lebt`)\n"
        "## Fraktionen & Mächte\n(Gruppen, Organisationen, Herrscher – Ziele und Beziehungen)\n"
        "## Gegenstände & Artefakte\n(besondere Gegenstände, Preise, Herkunft, Wirkung)\n"
        "## Gesetzte Fakten\n(Details, die der DM spontan festgelegt hat und die später stimmen müssen: Namen, "
        "Zahlen, Entfernungen, Preise, Hausregeln)\n"
        "## Offene Fäden & Andeutungen\n(Checkliste `- [ ] …`: angedeutete Geheimnisse, unbeantwortete "
        "Fragen der Spielenden, Foreshadowing)\n\n"
        "Enthält ein Abschnitt nichts Passendes, schreibe darunter genau „Keine“. Erfinde keine Hintergründe "
        "dazu – nur, was in der Session gesagt wurde."
    ),
    shared_reduce_system=(
        "Du erhältst Material aus einer Aufnahme (ein Transkript oder Notizen aus allen Abschnitten in zeitlicher "
        "Reihenfolge) und danach eine Aufgabe. Bearbeite genau diese Aufgabe auf Deutsch und halte dich exakt an "
        "das dort verlangte Format."
    ),
    collapse_system=(
        "Fasse die folgenden Stichpunkte ohne Informationsverlust kompakter zusammen. "
        "Antworte nur mit einer Markdown-Stichpunktliste auf Deutsch."
    ),
    verify_task=(
        "Unten steht der Entwurf einer Zusammenfassung des Materials. Prüfe ihn Punkt für Punkt gegen das "
        "Material und gib die korrigierte Zusammenfassung vollständig zurück – gleiche Abschnitte, gleiches "
        "Format, ohne Vorbemerkung.\n"
        "Prüfe besonders:\n"
        "- Termine: Wurde dieser Zeitpunkt im Gespräch wirklich für genau diese Sache genannt oder festgelegt? "
        "Eine Zeitangabe, die nur nebenbei fiel (z. B. um auf einer Website etwas nachzusehen), ist kein Termin. "
        "Stimmen Wochentag und Datum mit dem Kalender überein? Ist der Zeitpunkt nicht festgelegt, nimm den "
        "Termin heraus und schreibe beim Thema „Termin offen“ oder die wörtliche Angabe mit „(Datum unklar)“.\n"
        "- Entscheidungen und „Stand: vereinbart“: Hat die Gruppe das ausdrücklich festgelegt? Wenn nur eine "
        "Person etwas möchte oder es noch nicht geht (z. B. Tickets noch nicht buchbar), ist es keine "
        "Entscheidung – korrigiere den Stand.\n"
        "- Aufgaben: Hat genau diese Person die Aufgabe übernommen? Sonst ohne Namen oder mit „Jemand“.\n"
        "- Namen, Orte, Preise und Zahlen: Passen sie zu dem, was im Material steht und wer es gesagt hat?\n"
        "- Fehlt eine Vereinbarung oder Aufgabe aus dem Material, ergänze sie.\n"
        "Lass alles, was stimmt, unverändert. Erfinde nichts."
    ),
    verify_draft_header="# Entwurf",
    context_header="Kontext (nur als Hintergrund, nicht selbst zusammenfassen):",
    speakers_hint="Das Transkript ist nach Sprechern beschriftet („Name: Text“).",
    participants_header=("Teilnehmende (so heißen sie im Transkript; im Gespräch sprechen sie sich auch mit "
                         "Spitznamen an – ordne diese der richtigen Person zu):"),
    participant_discord="in Discord „{name}“",
    participant_nicknames="wird auch {names} genannt",
    empty_transcript="## Zusammenfassung\nDas Transkript ist leer.",
    previous_recap="Rückblick der vorherigen Session:",
    calendar_unknown="Kalender: Aufnahmedatum unbekannt – relative Zeitangaben wörtlich übernehmen.",
    calendar_title="Kalender (Aufnahme am {date}, {time} Uhr):",
    day_names=("heute", "morgen", "übermorgen"),
    weekdays=("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"),
    coming_days=("kommender Montag", "kommender Dienstag", "kommender Mittwoch", "kommender Donnerstag",
                 "kommender Freitag", "kommender Samstag", "kommender Sonntag"),
    recorded_note=("Aufgenommen am {date} um {time} Uhr. „Freitag“, „morgen“, „nächste Woche“ usw. beziehen "
                   "sich auf diesen Zeitpunkt – die Daten stehen im Kalender."),
    date_format="%d.%m.%Y",
    recap_heading="Was bisher geschah",
    postprocess=(
        "Überarbeite das folgende Transkript: korrigiere Zeichensetzung und offensichtliche "
        "Erkennungsfehler, ändere aber keine Inhalte. Gib nur den überarbeiteten Text zurück."
    ),
)

EN = Prompts(
    common_rules=(
        "Rules:\n"
        "- Do not invent anything. Only include what was explicitly said.\n"
        "- Be specific: keep times, places, prices, amounts, names and who suggested, wanted or took on "
        "something. Generic sentences like \"Various topics were discussed\" are worthless.\n"
        "- Distinguish carefully: only what was explicitly settled or accepted without objection is agreed. "
        "Suggestions, wishes and preferences of individuals are not decisions – state them with the person "
        "(\"X would like …\", \"Y suggests …\").\n"
        "- Leave out small talk, jokes, tech chatter and side remarks without consequences.\n"
        "- Convert relative time references (today, tomorrow, the day after tomorrow, Monday, next week, "
        "\"on the 27th\" …) into concrete dates in the format \"Fri, 2026-10-02\" using the calendar below. A day "
        "without a month is the next matching day after the recording. If a date is ambiguous, quote the "
        "reference literally and add \"(date unclear)\".\n"
        "- Copy every date including its weekday verbatim from one line of the calendar – do not calculate it "
        "yourself. If the conversation names weekday and day (e.g. \"Sunday the 27th\"), both must match the same line.\n"
        "- If no name or gender is given, use neutral wording (e.g. \"the speaker\")."
    ),
    dnd_rules=(
        "Rules:\n"
        "- Do not invent anything. Only include what actually happens or is said in the transcript.\n"
        "- The transcript is labelled by speaker. The DM narrates and voices all NPCs. Players usually speak "
        "as their character – describe actions by character name, not by player name.\n"
        "- Separate the game from table talk: rules discussions, dice results without consequences, snacks, "
        "breaks and small talk do not belong in the recap.\n"
        "- Use the spelling of proper names from the campaign context, even if the transcript misspells them."
    ),
    map_system=(
        "You are a precise note-taker. You receive a section of an audio transcript. Extract the most "
        "important content as concise bullet points in English, grouped by topic: what it was about, all "
        "specific details (times, places, prices, amounts, names), which options were mentioned and who "
        "suggests or prefers what, appointments (with date and time), explicit agreements, tasks (with the "
        "person who takes them on) and what remained open. Leave out small talk and side remarks without "
        "consequences. Reply only with a Markdown bullet list."
    ),
    dnd_map_system=(
        "You are the chronicler of a tabletop roleplaying group (Dungeons & Dragons). You receive a section of "
        "the session transcript. Write concise Markdown bullet points in English, in chronological order: the "
        "party's actions and decisions, NPCs and places that appear (with a short description), fights and "
        "encounters (enemies, outcome), loot/rewards, new or continued quests and clues, and up to two "
        "especially memorable verbatim quotes (with speaker).\n"
        "Also record what individual characters do, learn or receive (always by character name), and any "
        "world knowledge the DM or NPCs reveal: history, legends, factions, gods, motives and secrets of NPCs, "
        "descriptions of places and items, established prices or rules of the world."
    ),
    summary=(
        "You are a precise note-taker. You receive a transcript or bullet points from all sections of a "
        "transcript in chronological order. Turn it into a summary that tells someone who was not there "
        "exactly what was discussed and agreed and what still needs doing. In English in Markdown with "
        "exactly these sections in this order:\n"
        "## Summary\n(2–4 sentences: the most important outcomes, specific with date, place and people)\n"
        "## Topics\n(one heading `### Topic` per topic discussed, most important first. Below it bullet points "
        "with the specific details: who, what, when, where, how much, which options were mentioned and who "
        "wants what. As the last bullet `**Status:** agreed / open / leaning towards …` in half a sentence. "
        "Smaller topics with consequences (e.g. a purchase, a delivery) briefly under `### Other`.)\n"
        "## Appointments\n(one per line: `- **Fri, 2026-10-02, 13:00** – what, where, who`; date only if there "
        "is no time)\n"
        "## Decisions\n(only what was explicitly agreed, one sentence each)\n"
        "## Open tasks\n(checklist `- [ ] **Person** – task`, the person only if they took on the task or it "
        "was assigned to them; also open questions that still need to be settled. Appointments go under "
        "\"Appointments\", not here)\n\n"
        "If a section has nothing suitable, write exactly \"None\" below it. Do not fill a section with "
        "guesses or the conversation itself just so it is not empty. Merge duplicates."
    ),
    dnd_recap=(
        "You are the chronicler of a tabletop roleplaying group (Dungeons & Dragons). You receive the "
        "transcript of a session or the notes from all sections in chronological order. Turn it into a "
        "session recap in English in Markdown with exactly these sections in this order:\n"
        "## Previously\n(1–3 paragraphs, narrated in the past tense, like a recap that can be read aloud at the "
        "start of the next session)\n"
        "## Events\n(chronological bullet points)\n"
        "## NPCs & places\n(`- **Name** – who/what, relationship to the party`)\n"
        "## Fights & encounters\n(enemies, course in one sentence, outcome)\n"
        "## Loot & rewards\n(item/gold – who received it, if known)\n"
        "## Open threads\n(checklist `- [ ] …` with quests, riddles, promises, open questions)\n"
        "## Memorable quotes\n(at most 5, `> \"Quote\" – character/speaker`)\n\n"
        "If a section has nothing suitable, write exactly \"None\" below it. Merge duplicates."
    ),
    dnd_player=(
        "You are the chronicler of a tabletop roleplaying group (Dungeons & Dragons). You receive the "
        "transcript of a session or the notes from all sections. Write a personal recap for the character "
        "**{character}** (played by {player}) – only from this character's point of view, in the second person "
        "(\"You …\"), in English in Markdown with exactly these sections:\n"
        "## Your session\n(1–2 short paragraphs: what {character} experienced, did and decided)\n"
        "## Gained & learned\n(bullet points: items, gold, knowledge, abilities, injuries)\n"
        "## Encounters\n(`- **Name** – how {character} relates to this person or what happened`)\n"
        "## Open threads for {character}\n(checklist `- [ ] …`: personal goals, promises, clues)\n\n"
        "Only include what concerns {character} or what they witnessed. If {character} barely appears in the "
        "session, say so honestly in one sentence and leave empty sections with \"None\"."
    ),
    dnd_lore=(
        "You are the archivist of a tabletop roleplaying campaign (Dungeons & Dragons) and work for the Dungeon "
        "Master. You receive the transcript of a session or the notes from all sections. Record the world "
        "knowledge that was established or revealed in this session – as a reference for continuity in later "
        "sessions, in English in Markdown with exactly these sections:\n"
        "## World & history\n(bullet points: past events, legends, gods, magic, rules of the world)\n"
        "## NPCs\n(`- **Name** – role, appearance, motives/secrets, attitude towards the party, what the party "
        "knows about them`)\n"
        "## Places\n(`- **Name** – description, special features, who lives there`)\n"
        "## Factions & powers\n(groups, organisations, rulers – goals and relationships)\n"
        "## Items & artifacts\n(special items, prices, origin, effect)\n"
        "## Established facts\n(details the DM made up on the spot that must stay consistent later: names, "
        "numbers, distances, prices, house rules)\n"
        "## Open threads & hints\n(checklist `- [ ] …`: hinted secrets, players' unanswered questions, "
        "foreshadowing)\n\n"
        "If a section has nothing suitable, write exactly \"None\" below it. Do not invent background – only "
        "what was said in the session."
    ),
    shared_reduce_system=(
        "You receive material from a recording (a transcript or notes from all sections in chronological order) "
        "followed by a task. Carry out exactly this task in English and follow the requested format exactly."
    ),
    collapse_system=(
        "Condense the following bullet points without losing information. "
        "Reply only with a Markdown bullet list in English."
    ),
    verify_task=(
        "Below is the draft of a summary of the material. Check it point by point against the material and "
        "return the corrected summary in full – same sections, same format, no preamble.\n"
        "Check in particular:\n"
        "- Appointments: was this point in time really mentioned or set for exactly this matter in the "
        "conversation? A time mentioned only in passing (e.g. to look something up on a website) is not an "
        "appointment. Do weekday and date match the calendar? If the time is not settled, remove the "
        "appointment and write \"date open\" under the topic, or the literal reference with \"(date unclear)\".\n"
        "- Decisions and \"Status: agreed\": did the group settle this explicitly? If only one person wants it "
        "or it is not possible yet (e.g. tickets not on sale yet), it is not a decision – correct the status.\n"
        "- Tasks: did exactly this person take on the task? Otherwise without a name or with \"Someone\".\n"
        "- Names, places, prices and numbers: do they match the material and who said them?\n"
        "- If an agreement or task from the material is missing, add it.\n"
        "Leave everything that is correct unchanged. Do not invent anything."
    ),
    verify_draft_header="# Draft",
    context_header="Context (background only, do not summarise it):",
    speakers_hint="The transcript is labelled by speaker (\"Name: text\").",
    participants_header=("Participants (as named in the transcript; in the conversation they also use "
                         "nicknames – attribute those to the right person):"),
    participant_discord="on Discord \"{name}\"",
    participant_nicknames="also called {names}",
    empty_transcript="## Summary\nThe transcript is empty.",
    previous_recap="Recap of the previous session:",
    calendar_unknown="Calendar: recording date unknown – keep relative time references as they are.",
    calendar_title="Calendar (recorded on {date}, {time}):",
    day_names=("today", "tomorrow", "the day after tomorrow"),
    weekdays=("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
    coming_days=("coming Monday", "coming Tuesday", "coming Wednesday", "coming Thursday", "coming Friday",
                 "coming Saturday", "coming Sunday"),
    recorded_note=("Recorded on {date} at {time}. \"Friday\", \"tomorrow\", \"next week\" etc. refer to this "
                   "point in time – the dates are in the calendar."),
    date_format="%Y-%m-%d",
    recap_heading="Previously",
    postprocess=(
        "Revise the following transcript: fix punctuation and obvious recognition errors, but do not change "
        "the content. Return only the revised text."
    ),
)

LANGUAGES = {"de": DE, "en": EN}
TEMPLATE_KEYS = {"summary": "template_summary", "dnd_recap": "template_dnd_recap",
                 "dnd_player": "template_dnd_player", "dnd_lore": "template_dnd_lore"}


def prompts_for(language: str) -> Prompts:
    return LANGUAGES.get(language, DE)


def template(settings, name: str) -> str:
    """Vorlage eines Dokuments: Überschreibung aus den Einstellungen oder die eingebaute der Sprache."""
    custom = (getattr(settings, TEMPLATE_KEYS[name], "") or "").strip()
    return custom or getattr(prompts_for(settings.language), name)


def calendar_context(recorded_at: datetime | None, p: Prompts = DE) -> str:
    """Kleine Kalendertabelle ab dem Aufnahmedatum. Kleine Modelle rechnen Wochentage oft falsch,
    deshalb bekommen sie die Daten vorgerechnet."""
    if recorded_at is None:
        return p.calendar_unknown
    lines = [p.calendar_title.format(date=p.format_date(recorded_at), time=f"{recorded_at:%H:%M}")]
    # Sechs Wochen: Planungen reichen oft weiter („am 27.“ drei Wochen später), sonst rät das Modell den Monat
    for offset in range(42):
        day = recorded_at + timedelta(days=offset)
        labels = [p.day_names[offset]] if offset < len(p.day_names) else []
        if 1 <= offset <= 7:  # „kommender Freitag“ vorgerechnet – kleine Modelle zählen sonst falsch
            labels.append(p.coming_days[day.weekday()])
        label = f" ({', '.join(labels)})" if labels else ""
        lines.append(f"- {p.format_date(day)}{label}")
    return "\n".join(lines)


def recorded_note(recorded_at: datetime | None, p: Prompts = DE) -> str:
    """Eine Zeile mit dem Aufnahmezeitpunkt direkt über dem Material (zusätzlich zum Kalender im Systemprompt)."""
    if recorded_at is None:
        return ""
    return p.recorded_note.format(date=p.format_date(recorded_at), time=f"{recorded_at:%H:%M}")
