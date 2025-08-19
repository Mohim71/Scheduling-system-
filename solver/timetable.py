from .data_loader import load_data
from collections import defaultdict

class TimetableProblem:
    def __init__(self, enrollments, rooms, prof_avail, prereqs):
        # 1. Core data
        self.enrollments = enrollments          # Course → set(StudentID)
        self.rooms       = rooms                # RoomID → {capacity, is_lab}
        self.prof_avail  = prof_avail           # Course → list(slot)
        self.prereqs     = prereqs              # Course → list of prereq Courses

        # 2. List of all courses
        self.courses = list(self.enrollments)

        # 3. Build conflict graph: which courses share students
        self.conflicts = {c: set() for c in self.courses}
        for i, c1 in enumerate(self.courses):
            for c2 in self.courses[i+1:]:
                if self.enrollments[c1] & self.enrollments[c2]:
                    self.conflicts[c1].add(c2)
                    self.conflicts[c2].add(c1)

        # 4. Neighbors map for CSP
        self.neighbors = {c: set(self.conflicts[c]) for c in self.courses}

        # 5. Domains: all (slot, room) pairs that fit capacity & professor availability
        self.domains = {}
        for c in self.courses:
            dom = []
            num_students = len(self.enrollments[c])
            for slot in self.prof_avail.get(c, []):
                for room_id, info in self.rooms.items():
                    if info["capacity"] >= num_students:
                        dom.append((slot, room_id))
            self.domains[c] = dom

    @classmethod
    def from_csv(cls, data_dir):
        # Now returns four things: enroll, rooms, avail, prereqs
        enroll, rooms, avail, prereqs = load_data(data_dir)
        return cls(enroll, rooms, avail, prereqs)
