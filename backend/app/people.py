"""Personen aus Discord-Aufnahmen: Discord-User-ID → echter Name und Spitznamen.

Der Discord-Bot schickt zu jeder Spur die User-ID mit (manifest.json). Die ID ändert sich nie, Anzeigenamen
schon – deshalb ist sie der Schlüssel. Wer zum ersten Mal in einer Aufnahme spricht, wird hier mit seinem
Discord-Namen eingetragen und kann danach im Dashboard einem echten Namen zugeordnet werden. Der echte Name
erscheint dann in Transkripten, Name und Spitznamen gehen ins Whisper-Glossar und in den Hinweis für die
Zusammenfassung. Gespeichert in data/people.json."""

from __future__ import annotations  # Methode `list` verdeckt sonst den Typ list (Python < 3.14)

import json
import logging
import re
import shutil
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path

log = logging.getLogger("whispernotes.people")

MAX_NAME = 80
MAX_NICKNAMES = 10


class PeopleError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


@dataclass
class Person:
    discord_id: str
    name: str = ""  # echter Name; leer = noch nicht zugeordnet
    nicknames: list[str] = field(default_factory=list)
    discord_name: str = ""  # zuletzt gesehener Anzeigename in Discord
    last_seen: str | None = None

    def display(self) -> str:
        """Name für Transkripte: echter Name, sonst der Discord-Name."""
        return self.name or self.discord_name or self.discord_id


def clean_nicknames(values) -> list[str]:
    """Spitznamen aus Liste oder Komma-Text, ohne Leere und Doppelte."""
    if isinstance(values, str):
        values = values.split(",")
    out: list[str] = []
    for value in values or []:
        text = str(value).strip()[:MAX_NAME]
        if text and text.lower() not in (v.lower() for v in out):
            out.append(text)
    return out[:MAX_NICKNAMES]


def valid_id(discord_id: str) -> bool:
    return bool(re.fullmatch(r"\d{5,25}", discord_id or ""))


class PeopleStore:
    def __init__(self, path: Path):
        self.path = path
        self.people: dict[str, Person] = {}
        self._load()

    def _load(self) -> None:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return
        except (OSError, ValueError) as exc:
            log.warning("%s nicht lesbar (%s) – ignoriert", self.path, exc)
            return
        for item in data if isinstance(data, list) else []:
            if isinstance(item, dict) and valid_id(str(item.get("discord_id", ""))):
                p = Person(discord_id=str(item["discord_id"]), name=str(item.get("name") or "")[:MAX_NAME],
                           nicknames=clean_nicknames(item.get("nicknames")),
                           discord_name=str(item.get("discord_name") or "")[:MAX_NAME],
                           last_seen=item.get("last_seen"))
                self.people[p.discord_id] = p

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps([asdict(p) for p in self.list()], ensure_ascii=False, indent=2), encoding="utf-8")
        shutil.move(tmp, self.path)

    def list(self) -> list[Person]:
        """Zuerst die noch nicht zugeordneten, dann alphabetisch."""
        return sorted(self.people.values(), key=lambda p: (bool(p.name), p.display().lower()))

    def get(self, discord_id: str) -> Person | None:
        return self.people.get(discord_id)

    def seen(self, speakers: list[tuple[str, str]]) -> None:
        """Teilnehmende einer Aufnahme eintragen bzw. ihren aktuellen Discord-Namen merken.
        `speakers`: (Discord-ID, Anzeigename). Unbekannte IDs (z. B. Tests ohne Discord) werden übergangen."""
        now = datetime.now().isoformat(timespec="seconds")
        changed = False
        for discord_id, discord_name in speakers:
            if not valid_id(discord_id):
                continue
            person = self.people.get(discord_id)
            if person is None:
                person = self.people[discord_id] = Person(discord_id=discord_id)
            if discord_name and discord_name != discord_id:
                person.discord_name = discord_name[:MAX_NAME]
            person.last_seen = now
            changed = True
        if changed:
            self._save()

    def add_known(self, entries: list[tuple[str, str, str]]) -> None:
        """Personen aus älteren Aufnahmen nachtragen: (Discord-ID, Discord-Name, zuletzt gesehen). Vorhandene
        Einträge bleiben unverändert."""
        added = False
        for discord_id, discord_name, when in entries:
            if valid_id(discord_id) and discord_id not in self.people:
                self.people[discord_id] = Person(discord_id=discord_id, discord_name=discord_name[:MAX_NAME],
                                                 last_seen=when)
                added = True
        if added:
            self._save()

    def update(self, discord_id: str, name: str | None = None, nicknames=None) -> Person:
        if not valid_id(discord_id):
            raise PeopleError(400, "Invalid Discord ID.")
        person = self.people.get(discord_id) or Person(discord_id=discord_id)
        if name is not None:
            person.name = name.strip()[:MAX_NAME]
        if nicknames is not None:
            person.nicknames = clean_nicknames(nicknames)
        self.people[discord_id] = person
        self._save()
        return person

    def delete(self, discord_id: str) -> None:
        if self.people.pop(discord_id, None) is None:
            raise PeopleError(404, "Person not found.")
        self._save()

    def name_for(self, discord_id: str, fallback: str) -> str:
        """Name für das Transkript: hinterlegter echter Name, sonst `fallback` (Discord-Name)."""
        person = self.people.get(discord_id)
        return person.name if person and person.name else fallback

    def terms(self, discord_ids: list[str]) -> list[str]:
        """Echte Namen und Spitznamen der Anwesenden – für das Whisper-Glossar."""
        out: list[str] = []
        for discord_id in discord_ids:
            person = self.people.get(discord_id)
            if person:
                out += [person.name] if person.name else []
                out += person.nicknames
        return out
