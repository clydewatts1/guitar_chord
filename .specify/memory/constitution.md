# guitar_chord Constitution

## Core Principles

### I. Clear Purpose
The code must execute the requirements for the `guitar_chord` application: practicing chord progressions by displaying 1 to 5 chord diagrams horizontally with associated tabs.

### II. Data Management
The chord library must handle multiple versions, inversions, and partial chords, stored as relative positions. It must be persisted both as a YAML file and in a SQLite database (`pysql`).

### III. Progression Management
Users must be able to manually generate chord progressions by selecting from the library and save them as YAML files.

### IV. Technology Stack
The application must be written strictly in Python and use a modern GUI framework (e.g., PyQt6, CustomTkinter, or Kivy).

### V. Test-First (TDD)
Tests should be written before implementation to ensure chord logic and data parsing is mathematically and musically correct.

## Additional Constraints

*   No pull request or commit should be made with failing tests.
*   Code must be modular, separating the data layer (YAML/SQLite), logic layer (chord generation/inversions), and presentation layer (GUI).

## Governance

All AI agents operating on this codebase must strictly adhere to these principles. Complexity must be justified prior to implementation.

**Version**: 1.0.0 | **Ratified**: 2026-02-24 | **Last Amended**: 2026-02-24
