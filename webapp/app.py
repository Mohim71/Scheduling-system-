import os, sys
# Ensure the project root (one level up) is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir)))

from flask import Flask, render_template, request
from solver.timetable import TimetableProblem
from solver.csp import CSPSolver

app = Flask(__name__)

def build_timetable(assignment):
    """
    Convert assignment {course: (slot, room)} into
    a dict { slot: { room: course, … }, … }
    """
    table = {}
    for course, (slot, room) in assignment.items():
        table.setdefault(slot, {})[room] = course
    return table

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Always use sample_data for now
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
        data_dir     = os.path.join(project_root, "sample_data")

        # Load data and solve CSP
        prob        = TimetableProblem.from_csv(data_dir)
        solver      = CSPSolver(prob)
        assignment, stats = solver.solve()

        # Prepare for template
        room_list  = sorted(prob.rooms.keys())
        timetable  = build_timetable(assignment)

        return render_template(
            "schedule.html",
            timetable=timetable,
            stats=stats,
            room_list=room_list
        )

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
