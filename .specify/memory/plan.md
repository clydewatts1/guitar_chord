# Implementation Plan: `guitar_chord` Architecture

**Branch**: `[001-core-application]` | **Date**: 2026-02-24 | **Spec**: `.specify/memory/spec.md`
**Input**: Feature specification from `.specify/memory/spec.md`

## Summary

The `guitar_chord` application is a desktop GUI tool for building and practicing chord progressions. The core technical challenges involve creating a robust data model capable of storing relative chord shapes (inversions, partial voicings) sourced from "Blues You Can Use", rendering these shapes dynamically onto a fretboard GUI, and managing state synchronization between YAML files and a SQLite database. 

## Technical Context

**Language/Version**: Python 3.10+
**Primary Dependencies**: PyQt6, Pydantic, sqlite3, sqlalchemy, pyyaml
**Storage**: Local SQLite database file (`chords.db`); Local YAML files (`.yaml`)
**Testing**: pytest
**Target Platform**: Desktop (Windows/macOS/Linux)
**Project Type**: Desktop GUI Application
**Performance Goals**: UI remains responsive; database querying <50ms.
**Constraints**: Must strictly adhere to "Blues You Can Use" geometry and shapes.

## Constitution Check

*   [x] **I. Clear Purpose:** The architecture explicitly separates the data layer from the GUI, focusing purely on chord rendering and progression practice.
*   [x] **II. Data Management:** SQLAlchemy and PyYAML are explicitly selected to handle the database and YAML synchronization for relative shapes.
*   [x] **III. Progression Management:** Architecture includes a service layer specifically for managing and serializing user progression state.
*   [x] **IV. Technology Stack:** Strictly Python 3.10+ and PyQt6.
*   [x] **V. Test-First (TDD):** The `tests/` directory is isolated, with architecture designed around dependency injection to allow for mocking.

## Project Structure

### Source Code

```text
src/
├── core/
│   ├── models.py           # Pydantic models (ChordShape, Voicing, Progression)
│   └── database.py         # SQLAlchemy setup and SQLite connection management
├── services/
│   ├── chord_service.py    # Logic connecting DB to models (fetching inversions, calculating relative frets)
│   └── file_io.py          # PyYAML serialization/deserialization for progressions
├── ui/
│   ├── main_window.py      # Main PyQt6 Controller
│   ├── components/
│   │   ├── chord_diagram.py# Custom PyQt6 widget for drawing shapes and tablature
│   │   └── selector.py     # Widget for browsing/searching the library
├── data/
│   ├── seed_chords.yaml    # The manual YAML database representing "Blues You Can Use"
│   └── chords.db           # Local SQLite instance (generated from seed on first run)
├── main.py                 # Application entrypoint

tests/
├── unit/
│   ├── test_models.py
│   └── test_chord_logic.py
├── integration/
│   ├── test_db_sync.py     # Tests for YAML <-> SQLite consistency
│   └── test_file_io.py     # Tests for saving/loading progressions
```

**Structure Decision**: A standard layered architecture has been selected. `core` handles data definitions, `services` handles business logic and external I/O, and `ui` is strictly responsible for presentation. This satisfies the Constitution's requirement for modularity and testability.
