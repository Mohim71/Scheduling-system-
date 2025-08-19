import os, sys
# Prepend the project root to sys.path so 'import solver' works
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir)))

import time
from collections import deque

class CSPSolver:
    def __init__(self, problem):
        # Keep reference to the problem for prereqs
        self.problem    = problem
       
        self.vars       = problem.courses
        # Make a copy so we can prune safely
        self.domains    = {v: list(problem.domains[v]) for v in self.vars}
        self.neighbors  = problem.neighbors
        self.assignment = {}

    def solve(self):
        start = time.time()
        # 1) Enforce arc consistency on all arcs
        self.ac3()
        # 2) Backtracking search with forward checking + heuristics
        result = self.backtrack()
        elapsed = time.time() - start
        stats = {
            "time_sec": round(elapsed, 4),
            "nodes_explored": None
        }
        return result, stats

    def ac3(self):
        queue = deque((xi, xj) for xi in self.vars for xj in self.neighbors[xi])
        while queue:
            xi, xj = queue.popleft()
            if self.revise(xi, xj):
                if not self.domains[xi]:
                    return False
                for xk in self.neighbors[xi] - {xj}:
                    queue.append((xk, xi))
        return True

    def revise(self, xi, xj):
        revised = False
        for vi in self.domains[xi][:]:
            if not any(self.is_consistent_pair(xi, vi, xj, vj)
                       for vj in self.domains[xj]):
                self.domains[xi].remove(vi)
                revised = True
        return revised

    def is_consistent_pair(self, xi, vi, xj, vj):
        slot_i, _ = vi
        slot_j, _ = vj
        # Conflicting courses cannot share slots
        if xj in self.neighbors[xi] and slot_i == slot_j:
            return False
        return True

    def backtrack(self):
        if len(self.assignment) == len(self.vars):
            return self.assignment
        var = self.select_unassigned_variable()
        for value in self.order_domain_values(var):
            if self.is_consistent(var, value):
                self.assignment[var] = value
                removed = self.forward_check(var, value)
                result = self.backtrack()
                if result:
                    return result
                # Undo
                del self.assignment[var]
                self.restore(removed)
        return None

    def select_unassigned_variable(self):
        unassigned = [v for v in self.vars if v not in self.assignment]
        # MRV
        mrv = min(unassigned, key=lambda v: len(self.domains[v]))
        # Degree tie-breaker
        ties = [v for v in unassigned
                if len(self.domains[v]) == len(self.domains[mrv])]
        if len(ties) > 1:
            mrv = max(ties, key=lambda v: len(self.neighbors[v]))
        return mrv

    def order_domain_values(self, var):
        # LCV
        def count_conflicts(val):
            slot_val, _ = val
            return sum(
                1
                for nbr in self.neighbors[var]
                if nbr not in self.assignment
                for v in self.domains[nbr]
                if v[0] == slot_val
            )
        return sorted(self.domains[var], key=count_conflicts)

    def is_consistent(self, var, val):
        slot_val, room_val = val

        # 1) Student‐conflict: neighbors can’t share slot
        for nbr in self.neighbors[var]:
            if nbr in self.assignment and self.assignment[nbr][0] == slot_val:
                return False

        # 2) Room‐conflict: no two courses in same room & slot
        for assigned_course, (s, r) in self.assignment.items():
            if s == slot_val and r == room_val:
                return False

        # 3) Prerequisite order: each prereq of var must be scheduled earlier
        for prereq in self.problem.prereqs.get(var, []):
            if prereq in self.assignment and self.assignment[prereq][0] >= slot_val:
                return False

        # 4) Post‐requisite order: if var is prereq of X, X must come after var
        for course, prereqs in self.problem.prereqs.items():
            if var in prereqs and course in self.assignment:
                if self.assignment[course][0] <= slot_val:
                    return False

        return True

    def forward_check(self, var, val):
        # Prune identical (slot,room) from all unassigned vars
        removed = []
        for nbr in self.vars:
            if nbr not in self.assignment:
                for v in self.domains[nbr][:]:
                    if v == val:
                        self.domains[nbr].remove(v)
                        removed.append((nbr, v))
        return removed

    def restore(self, removed):
        for (nbr, v) in removed:
            self.domains[nbr].append(v)


if __name__ == "__main__":
    # Quick smoke‐test
    script_dir   = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, os.pardir))
    data_dir     = os.path.join(project_root, "sample_data")
    print(f"Loading sample_data from: {data_dir!r}\n")

    # Load problem and create solver
    from solver.timetable import TimetableProblem
    prob   = TimetableProblem.from_csv(data_dir)
    solver = CSPSolver(prob)

    # --- DEBUG PRINTS ---
    print("Domains by course:")
    for c in solver.vars:
        print(f"  {c}: {solver.domains[c]}")
    print("\nPrerequisites:", prob.prereqs, "\n")
    # ---------------------

    # Attempt to solve
    assignment, stats = solver.solve()
    print("Assignment:", assignment)
    print("Stats:", stats)
