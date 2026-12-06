# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.2.0] – 2026-12-06

### Changed

- Thinking for summaries is now a choice instead of on/off: off, on, or on with level low/medium/high
  (`OLLAMA_THINK`; old `true`/`false` values keep working). Levels are only understood by some models (e.g. gpt-oss).
- With thinking enabled, each Ollama call (per section) automatically gets a longer time limit
  (`OLLAMA_THINK_TIMEOUT_FACTOR`, default 3×) and extra room for the answer (`OLLAMA_THINK_EXTRA_TOKENS`,
  default 8192), because Ollama counts thinking tokens towards the answer length.
- Summary template reworked: one section per topic with specific details (who, when, where, how much), the
  options mentioned and who prefers what, and a status line; preferences are no longer reported as decisions,
  small talk is left out, tasks name the person who took them on.
- The calendar given to the model now covers six weeks instead of two, so dates like "on the 27th" get the
  right month.

### Added

- People list for Discord recordings (Settings → "People (Discord)", stored in `data/people.json`): each Discord
  user (by user ID) can get a real name and nicknames. Future Discord transcripts use the real name, Whisper gets
  name and nicknames as glossary terms, and the summary is told who is who (including Discord names and
  nicknames). Everyone who speaks in a recording is added automatically. "Name speakers" on a Discord recording
  can remember the names for future recordings, and a button applies the names to existing Discord recordings
  (optionally recreating their summaries).
- Optional verification pass for summaries (setting "Verify summary", `SUMMARY_VERIFY`, off by default): a second
  call checks appointments, decisions and tasks of the draft against the conversation and corrects unsupported
  ones. If the check returns nothing usable, the draft is kept. With small models it can introduce new mistakes,
  so try it with your model before relying on it.
- The recording date and time now also stand directly above the material, and the calendar marks the
  "coming Friday" etc. for the next seven days.

### Fixed

- Re-transcribing a Discord recording no longer resets renamed speakers to their Discord names.
- The settings page no longer overflows the screen width on phones.
- If a thinking model returns an empty answer (its whole budget spent on thinking), the call is repeated once
  without thinking.

## [0.1.1] – 2026-10-29

### Added

- English versions of the manual (`docs/manual.md`) and the Docker guide (`docs/docker.en.md`); the English README
  links to them, every manual has a language switch at the top.

## [0.1.0] – 2026-10-28

Initial public release.

### Added

- OpenAI-compatible transcription API (`POST /v1/audio/transcriptions`) around whisper.cpp, with on-demand
  `whisper-server`, a request queue and an optional separate Whisper model for voice commands (Home Assistant)
- Dashboard for long recordings: upload, splitting, live progress, transcript viewer with audio playback,
  map-reduce summaries through Ollama or OllamaProxy, adapted to the model's context size
- Speaker detection with sherpa-onnx (CPU) or pyannote.audio (GPU), naming by audio samples, voice profiles per campaign
- D&D tab: campaigns with party and glossary, session recaps, recaps per player character and world lore for the DM
- Discord bot that records voice channels with one track per person and posts the summaries
- BasaltNotes export and glossary from the campaign wiki
- Interface, status messages and summaries in English and German; editable summary templates
- Optional access protection with an API key and a dashboard password
- Docker images for AMD (Vulkan + ROCm), NVIDIA (CUDA) and CPU only; native setup for macOS (Apple Silicon)

[0.1.0]: https://github.com/Poldion/WhisperNotes/releases/tag/v0.1.0
