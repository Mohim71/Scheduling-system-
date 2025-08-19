# CSP-Based Course Timetable Scheduler

## Overview
This project is a lightweight web app that generates a conflict-free course timetable using a Constraint Satisfaction Problem (CSP) solver.  
- Models courses, rooms, student enrollments, professor availabilities, and prerequisites as CSP variables, domains, and constraints.  
- Uses AC-3 arc-consistency, MRV/LCV heuristics, forward-checking, and backtracking to find a valid assignment of courses to time-slots and rooms.  
- Enforces:  
  - No student overlap in the same slot  
  - Room capacity and uniqueness (no double-booking)  
  - Professor availability windows  
  - Prerequisite ordering (course A must come before course B)

## Prerequisites
- Python 3.8 or newer  
- `pip`  
- The following Python packages (pinned in `requirements.txt`):  
  - Flask  
  - pandas  

## Project Structure
pydon-schedular/
├── solver/ # CSP engine and problem model
│ ├── csp.py
│ ├── data_loader.py
│ └── timetable.py
├── webapp/ # Flask app and templates
│ ├── init.py
│ ├── app.py
│ └── templates/
│ ├── index.html
│ └── schedule.html
├── sample_data/ # CSV inputs
│ ├── enrollments.csv
│ ├── rooms.csv
│ ├── prof_avail.csv
│ └── prerequisites.csv
├── requirements.txt # pinned dependencies
└── README.md # this file

## Setup & Run

1. **Clone the repo** (or copy the folder).
2. **Install dependencies** (globally or in a venv):
   ```bash
   pip install -r requirements.txt
Verify sample data is in sample_data/ and adjust CSVs if needed.

Start the web app from the project root:

bash

python -m webapp.app
Open your browser at http://127.0.0.1:5000/ and click Generate Timetable.


CSV Formats
enrollments.csv

csv

Course,StudentID
CS101,1001
CS102,1002
rooms.csv

csv

RoomID,Capacity,IsLab
R1,30,False
R2,20,True
prof_avail.csv

csv

Course,Slot
CS101,0
CS101,2
prerequisites.csv

csv

Course,PrereqCourse
CS102,CS101
CS103,CS102



Slots are zero-indexed integers (e.g. 0,1,2,…).