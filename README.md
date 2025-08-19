# Pydon-Schedular — CSP-Based Course Timetable Scheduler

[![GitHub release](https://img.shields.io/github/v/release/Mohim71/Scheduling-system-)](https://github.com/Mohim71/Scheduling-system-/releases)
[![License](https://img.shields.io/github/license/Mohim71/Scheduling-system-)](https://github.com/Mohim71/Scheduling-system-/blob/main/LICENSE)
[![Made with Python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)](https://www.python.org/)

A lightweight Flask web app that assembles a conflict-free course timetable using a Constraint Satisfaction Problem (CSP) model.


# Pydon-Schedular — CSP-Based Course Timetable Scheduler

A lightweight Flask web app that assembles a conflict-free course timetable using a Constraint Satisfaction Problem (CSP) model.



---

## Features (intended)
- Model courses, rooms, enrollments, professor availability, and prerequisites.
- Enforce constraints:
  - No student attends two courses in the same slot.
  - Room capacity respected; no double-booking of a room in a slot.
  - Professor availability windows respected.
  - Prerequisite ordering: a prereq course must be scheduled before its dependent course.
- CSP solver with standard techniques (as suggested by the docs):
  - AC-3 arc consistency
  - MRV/LCV variable/value ordering
  - Forward checking + backtracking search
- Minimal Flask UI to generate and view the timetable as a grid.

---

## Project Structure
```
pydon-schedular/
├── requirements.md
├── requirements.txt
├── sample_data/
│   ├── enrollments.csv
│   ├── prerequisites.csv
│   ├── prof_avail.csv
│   ├── rooms.csv
├── solver/
│   ├── csp.py
│   ├── data_loader.py
│   ├── timetable.py
│   ├── __pycache__/
├── webapp/
│   ├── __init__.py
│   ├── app.py
│   ├── __pycache__/
│   ├── static/
│   ├── templates/
│   │   ├── index.html
│   │   ├── schedule.html
```
Key parts:
- `webapp/` — Flask app (`app.py`) and HTML templates.
- `solver/` — CSP problem and solver (see Status below for missing pieces).
- `sample_data/` — CSVs defining inputs (see Data Schema).
- `requirements.txt` — pinned dependencies.

---

## Status of Core Files
These files include `...` placeholders and need completion before running the solver/UI fully:

- solver/csp.py
- requirements.md

What to complete (high level):
- `solver/timetable.py`: build the conflict graph from shared students; compute domains as `(slot, room)` pairs that can host the course (capacity + availability).
- `solver/data_loader.py`: implement `load_data(data_dir)` to read all CSVs into Python dicts and return `(enrollments, rooms, prof_avail, prereqs)`.
- `solver/csp.py`:
  - AC-3 routine (`revise`, `ac3`) using `is_consistent_pair`.
  - Backtracking search (`backtrack`) with MRV for variable selection and LCV for value ordering.
  - Prerequisite constraint check: if `(A -> B)` then `slot(A) < slot(B)` in partial/complete assignments.
- `webapp/app.py` / templates: wire a POST to trigger solve and render the grid (the scaffolding exists).

---

## Data Schema (CSVs)

All CSVs live under `sample_data/`. Slots are zero-indexed integers (0, 1, 2, ...).

### `enrollments.csv`
| Column     | Type   | Example |
|------------|--------|---------|
| `Course`   | str    | `CS101` |
| `StudentID`| str/int| `1001`  |

Used to detect course conflicts (shared students).

### `rooms.csv`
| Column     | Type | Example |
|------------|------|---------|
| `RoomID`   | str  | `R1`    |
| `Capacity` | int  | `30`    |
| `IsLab`    | bool (True/False) | `False` |

A course may only use rooms with sufficient capacity. (`IsLab` allows future lab-only rules.)

### `prof_avail.csv`
| Column   | Type | Example |
|----------|------|---------|
| `Course` | str  | `CS101` |
| `Slot`   | int  | `2`     |

A course can only be scheduled in the listed slots for that course.

### `prerequisites.csv`
| Column         | Type | Example |
|----------------|------|---------|
| `Course`       | str  | `CS103` |
| `PrereqCourse` | str  | `CS102` |

Imposes ordering: `PrereqCourse` must be scheduled before `Course`.

---

## How It Works (intended design)

1) Problem building (`TimetableProblem`)
   - Build a conflict graph: connect any two courses that share at least one student.
   - For each course, build its domain = all `(slot, room)` pairs where:
     - `slot` is in the availability for that course, and
     - selected `room` has `Capacity >= #enrolled students`.

2) Pre-processing: Run AC-3 to prune domain values that violate binary constraints (e.g., conflicting courses cannot share the same slot).

3) Search:
   - Choose next course via MRV (smallest domain first).
   - Order candidate `(slot, room)` values via LCV (least-constraining first).
   - Use forward checking after each assignment.
   - Enforce prerequisite constraint during consistency checks.

4) Result: A mapping `{{course -> (slot, room)}}` which the UI renders as a timetable grid.

---

```

On the home page, click "Generate Timetable" to invoke the solver on `sample_data/` and see the schedule grid.

---

## Example Output (UI)

- `/` (GET): Landing page with a button to generate a schedule.
- `/` (POST): Builds a `TimetableProblem` from `sample_data/`, solves it, and renders `schedule.html` with a slot x room table and basic stats.

---

## Development Notes

- Python version: the repo includes `__pycache__` compiled with CPython 3.13; use Python 3.10+ for best compatibility.
- `requirements.txt` (cleaned list):
```
blinker==1.9.0
click==8.2.1
colorama==0.4.6
Flask==3.1.1
itsdangerous==2.2.0
Jinja2==3.1.6
MarkupSafe==3.0.2
numpy==2.2.6
pandas==2.2.3
python-dateutil==2.9.0.post0
pytz==2025.2
six==1.17.0
tzdata==2025.2
Werkzeug==3.1.3
```
