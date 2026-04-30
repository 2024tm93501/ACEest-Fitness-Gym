# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ACEest** is a Python/Tkinter desktop fitness coaching management application built as a DevOps CI/CD pipeline assignment (2026 batch). The repository contains 10 iterative versions of the same app under `The code versions for DevOps Assignment/`, demonstrating progressive feature development from a basic UI skeleton to a full-featured client management system.

## Running the Application

No build step is required — each version is a self-contained Python script:

```bash
python "The code versions for DevOps Assignment/Aceestver-3.2.4.py"
```

**Required dependencies** (install manually, no requirements.txt exists):
```bash
pip install matplotlib fpdf2
```
`tkinter` and `sqlite3` ship with standard Python 3.

## Version History

| File | Key Addition |
|------|-------------|
| `Aceestver-1.0.py` | Basic Tkinter skeleton |
| `Aceestver-1.1.py` | Dark theme, styling |
| `Aceestver1.1.2.py` | Input validation, adherence tracking |
| `Aceestver2.0.1.py` | SQLite persistence (basic) |
| `Aceestver-2.1.2.py` | Program templates, calorie calculations |
| `Aceestver-2.2.1.py` | Multi-panel UX |
| `Aceestver-2.2.4.py` | Full DB schema (workouts, exercises, metrics) |
| `Aceestver-3.0.1.py` | Matplotlib charts, PDF export |
| `Aceestver-3.1.2.py` | Login + role-based access |
| `Aceestver-3.2.4.py` | Final: analytics, workout history, BMI |

## Architecture

Each version is a **single monolithic file** with one class (`ACEestApp`) that owns all layers:

- **Database** — SQLite (`aceest_fitness.db`, auto-created on first run). Schema: `users` → `clients` → `progress`, `workouts` (→ `exercises`), `metrics`.
- **UI** — Tkinter with dark theme (`#1a1a2e` background, `#d4af37` gold accents). Views are swapped by destroying/rebuilding frames; v2.2.4+ uses a `ttk.Notebook` for tabs.
- **Business logic** — lives in the same class: `generate_program()`, calorie math, PDF export via FPDF, charts via Matplotlib.

**Data flow:**
```
Login screen → dashboard() → tabbed views
                               ├─ Client Management (CRUD → SQLite)
                               ├─ Analytics (SQLite → Matplotlib → canvas)
                               └─ Reports (SQLite → FPDF → .pdf file)
```

## Assignment Context

This project exists to have *something real* to build DevOps tooling around. When adding CI/CD, containerization, or automation, target the latest version (`3.2.4`) as the canonical source. The progression across versions is intentional and should be preserved as-is for the assignment narrative.

Known gaps the assignment likely asks you to address:
- No `requirements.txt` / dependency management
- No automated tests or linting
- No `Dockerfile`
- No CI pipeline (GitHub Actions or equivalent)
- Passwords stored in plaintext in SQLite
