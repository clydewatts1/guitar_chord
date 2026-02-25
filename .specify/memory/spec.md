# Feature Specification: Guitar Chord Progression Practice App

**Feature Branch**: `[001-core-application]`  
**Created**: 2026-02-24
**Status**: Draft  
**Input**: "Show 1 to 5 horizontal chord diagrams with tabs, backed by a YAML/SQLite chord library handling inversions and relative positions (based on 'Blues You Can Use'), built in a Python GUI, allowing users to build and save custom YAML progressions."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View and Practice a Basic Chord Progression (Priority: P1)

As a guitarist, I want to load a sequence of 1 to 5 chords and see their diagrams horizontally alongside their tablature so that I can practice smoothly transitioning between them.

**Why this priority**: Displaying the visual representation of chords is the core value proposition of the app.

**Independent Test**: Can display hardcoded mockup chords horizontally with diagrams and text-based tabs in the GUI.

**Acceptance Scenarios**:
1. **Given** the app is launched and a sequence of 3 mock chords is loaded, **When** the main view renders, **Then** 3 distinct chord diagrams and tabs are displayed side-by-side horizontally.

---

### User Story 2 - Build a Custom Progression from the Library (Priority: P1)

As a user, I want to search or browse the chord library and select chords to build my own practice progression.

**Why this priority**: Without this, the app only shows static content. The user needs to dynamically generate their practice routine.

**Independent Test**: The user can open a selection menu, pick chords, and they appear sequentially in the main viewing area.

**Acceptance Scenarios**:
1. **Given** the main view is empty, **When** I trigger the chord selector and choose "A7", **Then** the "A7" diagram appears in the first slot on the screen.

---

### User Story 3 - Comprehensive Chord Storage (Priority: P2)

As a power user, I want the library to handle complex chord data including root notes, inversions, partial chords (e.g., shell voicings), and relative positions (movable shapes) so that I'm not restricted to just open chords. Crucially, the foundational library must be based precisely on the voicings taught in the book "Blues You Can Use - Guitar Chords".

**Why this priority**: Required for intermediate/advanced practice and ensuring the app delivers specific pedagogical value tied to a well-known instruction method.

**Independent Test**: The database can store and accurately render a movable shape (like a barre chord or Blues 7th voicing) exactly as depicted in the source book, at different specific frets.

**Acceptance Scenarios**:
1. **Given** a relative "E shape" dominant 7th shape in the database, **When** I request an "A7" using this shape, **Then** the app renders the chord diagram correctly anchored at the 5th fret.

---

### User Story 4 - Persistence of Data (Priority: P2)

As a user, I want to save my constructed chord progressions as YAML files so I can reload them in future practice sessions. Furthermore, the core chord library should be accessible via both YAML (for easy manual editing) and SQLite (for fast querying).

**Why this priority**: Ensures practice routines aren't lost when the app closes and data remains manageable.

**Independent Test**: Can export the current 5-chord view to a `.yaml` file, clear the screen, and reload the exact state from the file.

**Acceptance Scenarios**:
1. **Given** 3 chords rendered on screen, **When** I trigger the "Save" action, **Then** a YAML file accurately describing that sequence is created.
2. **Given** an empty screen, **When** I load a valid YAML progression file, **Then** the UI populates with the correct chords from the file.

---

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST display between 1 to 5 chord diagrams horizontally on the screen at one time.
- **FR-002**: System MUST render associated guitar tablature alongside/underneath the chord diagrams.
- **FR-003**: System MUST provide a modern Python-based GUI (e.g., PyQt6, CustomTkinter) for user interaction.
- **FR-004**: System MUST allow manual selection of chords from the library to populate the progression slots.
- **FR-005**: System MUST handle multiple versions of a single chord (e.g., different voicings or inversions of C Major).
- **FR-006**: System MUST handle partial chords (where not all 6 strings are played).
- **FR-007**: System MUST store chord definitions using relative positioning (to allow shapes to be moved up and down the neck).
- **FR-008**: System MUST support exporting and importing user-generated chord progressions to/from YAML files.
- **FR-009**: System MUST read and store the base chord library using both a YAML file and a SQLite database.
- **FR-010**: System MUST initially populate its YAML and SQLite chord library strictly referencing the chord forms and voicings found in the book "Blues You Can Use - Guitar Chords".

### Key Entities

- **ChordShape**: Represents the relative positioning of fingers on strings (e.g., the "E shape" barre).
- **Voicing**: A specific instance of a chord, denoting the exact frets played, whether it's an inversion, or a partial chord.
- **Progression**: An ordered list of 1 to 5 `Voicing` objects.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Application launches successfully and displays a functional GUI window.
- **SC-002**: User can select 5 chords from the library and they accurately render horizontally without UI overlap.
- **SC-003**: A user can create a progression, save it as YAML, restart the app, and accurately reload the progression.
