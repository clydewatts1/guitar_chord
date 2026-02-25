# Tasks: Guitar Chord Progression Practice App

**Input**: Design documents from `.specify/memory/`
**Prerequisites**: plan.md (required), spec.md (required), constitution.md (required)

## Phase 1: Setup & Foundational Infrastructure

**Purpose**: Initialize the Python environment, GUI skeleton, and database connections.

- [ ] T001 Initialize Python virtual environment and install dependencies (`PyQt6`, `pydantic`, `sqlalchemy`, `pyyaml`, `pytest`)
- [ ] T002 Create the project directory structure defined in `plan.md`
- [ ] T003 Setup SQLAlchemy engine and SQLite database session management in `src/core/database.py`
- [ ] T004 Create foundational Pydantic models (`Voicing`, `ChordShape`, `Progression`) in `src/core/models.py`
- [ ] T005 Construct the base PyQt6 `MainWindow` skeleton in `src/ui/main_window.py` with an empty grid layout.

---

## Phase 2: User Story 1 - View and Practice a Basic Chord Progression (Priority: P1)

**Goal**: Display up to 5 hardcoded chord diagrams horizontally with tab.

- [ ] T006 [P] [US1] Create unit tests for chord diagram drawing logic in `tests/unit/test_chord_logic.py`
- [ ] T007 [US1] Build the custom `ChordDiagram` PyQt6 widget in `src/ui/components/chord_diagram.py` capable of drawing frets, dots, and rendering text tabs below them.
- [ ] T008 [US1] Update `src/ui/main_window.py` to instantiate 5 `ChordDiagram` widgets horizontally.
- [ ] T009 [US1] Hardcode 3 mock `Voicing` objects directly in `main.py` and pass them to the UI to verify rendering.

**Checkpoint**: Launching `main.py` displays 3 static chords horizontally with tabs.

---

## Phase 3: User Story 3 - Comprehensive Chord Storage (Priority: P2)
*(Note: Implementing storage first makes the selection logic in US2 much easier to build).*

**Goal**: Populate the SQLite/YAML library strictly using "Blues You Can Use" voicings and handle relative positioning.

- [ ] T010 [P] [US3] Create integration tests verifying PyYAML to SQLite synchronization in `tests/integration/test_db_sync.py`
- [ ] T011 [US3] Create `src/data/seed_chords.yaml` and manually transcribe a comprehensive set of "Blues You Can Use" root-shapes and voicings.
- [ ] T012 [US3] Build `src/services/chord_service.py` with a method to read `seed_chords.yaml` and populate the `chords.db` via SQLAlchemy.
- [ ] T013 [US3] Add a function in `chord_service.py` that takes a base `ChordShape`, a requested key, and calculates the exact frets (relative positioning) for the final `Voicing`.

**Checkpoint**: The database is fully seeded and can accurately answer queries for complex relative chords.

---

## Phase 4: User Story 2 - Build a Custom Progression from the Library (Priority: P1)

**Goal**: Allow users to browse the DB and generate their own 5-chord sequence.

- [ ] T014 [US2] Build a `Selector` PyQt6 widget in `src/ui/components/selector.py` that queries `chord_service.py` and lists available chords.
- [ ] T015 [US2] Integrate the `Selector` into `src/ui/main_window.py`.
- [ ] T016 [US2] Wire the UI signals so that selecting a chord in the `Selector` dynamically instantiates a new `ChordDiagram` in the next available horizontal slot.
- [ ] T017 [US2] Remove the hardcoded mock chords from `main.py`.

**Checkpoint**: User can launch the app, click a dropdown, select 'A7', and it renders correctly.

---

## Phase 5: User Story 4 - Persistence of Data (Priority: P2)

**Goal**: Save generated progressions to YAML and load them back.

- [ ] T018 [P] [US4] Create unit tests for reading/writing YAML progression files in `tests/unit/test_file_io.py`.
- [ ] T019 [US4] Implement `save_progression` and `load_progression` methods in `src/services/file_io.py`.
- [ ] T020 [US4] Add "Save" and "Load" buttons to `src/ui/main_window.py`.
- [ ] T021 [US4] Wire the buttons to extract the current list of `Voicing`s from the UI, pass them to `file_io.py`, and conversely, load them from a file back into the UI arrays.

**Checkpoint**: App state can be fully saved and restored between sessions.
