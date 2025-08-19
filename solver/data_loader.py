import os
import pandas as pd
from collections import defaultdict

def load_prereqs(data_dir):
    
    fp = os.path.join(data_dir, "prerequisites.csv")
    if not os.path.exists(fp):
        return {}
    df = pd.read_csv(fp)
    prereqs = defaultdict(list)
    for _, row in df.iterrows():
        prereqs[row["Course"]].append(row["PrereqCourse"])
    return dict(prereqs)

def load_data(data_dir):
    
    # Paths
    enroll_fp = os.path.join(data_dir, "enrollments.csv")
    rooms_fp  = os.path.join(data_dir, "rooms.csv")
    avail_fp  = os.path.join(data_dir, "prof_avail.csv")
    # Load DataFrames
    enroll_df = pd.read_csv(enroll_fp)
    rooms_df  = pd.read_csv(rooms_fp)
    avail_df  = pd.read_csv(avail_fp)
    # Build enrollments: Course → set of StudentIDs
    enrollments = defaultdict(set)
    for _, row in enroll_df.iterrows():
        enrollments[row["Course"]].add(int(row["StudentID"]))
    # Build rooms: RoomID → {capacity, is_lab}
    rooms = {}
    for _, row in rooms_df.iterrows():
        rooms[row["RoomID"]] = {
            "capacity": int(row["Capacity"]),
            "is_lab":    bool(row["IsLab"])
        }
    # Build prof_avail: Course → list of allowed slots
    prof_avail = defaultdict(list)
    for _, row in avail_df.iterrows():
        prof_avail[row["Course"]].append(int(row["Slot"]))
    # Build prereqs: Course → list of prereq Courses
    prereqs = load_prereqs(data_dir)
    return dict(enrollments), rooms, dict(prof_avail), prereqs

if __name__ == "__main__":
    # Quick smoke-test
    script_dir   = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, os.pardir))
    data_dir     = os.path.join(project_root, "sample_data")
    print(f"Loading CSVs from: {data_dir!r}")

    enroll, rooms, avail, prereqs = load_data(data_dir)
    print("Enrollments:", enroll)
    print("Rooms:", rooms)
    print("Prof avail:", avail)
    print("Prerequisites:", prereqs)
