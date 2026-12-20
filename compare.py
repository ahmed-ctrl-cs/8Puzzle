import csv
import random

from algorithms import ALGORITHMS, DEFAULT_ALGORITHMS
from puzzle import GOAL_STATE, is_solvable, random_solvable_state, state_to_text

CSV_HEADER = [
    "puzzle", "scramble_steps", "goal", "algorithm", "found", "solution_length",
    "nodes_expanded", "nodes_generated", "max_frontier", "time_seconds",
]

def make_puzzles(count, scramble=25, seed=1, goal=GOAL_STATE):
    rng = random.Random(seed)
    puzzles = []
    seen = set()
    guard = 0
    while len(puzzles) < count and guard < count * 50:
        guard += 1
        state = random_solvable_state(scramble, rng, goal)
        if state in seen or not is_solvable(state, goal):
            continue
        seen.add(state)
        puzzles.append(state)
    return puzzles

def run_comparison(puzzles, algorithm_keys=DEFAULT_ALGORITHMS, csv_path="results.csv",
                   verbose=True, scramble=None, goal=GOAL_STATE, goal_name="end"):
    unknown = [k for k in algorithm_keys if k not in ALGORITHMS]
    if unknown:
        raise ValueError("unknown algorithm(s): %s (choose from %s)"
                         % (", ".join(unknown), ", ".join(ALGORITHMS)))

    rows = []
    for number, state in enumerate(puzzles, start=1):
        if verbose:
            print("\nPuzzle %d:  %s" % (number, state_to_text(state)))
        for key in algorithm_keys:
            result = ALGORITHMS[key](state, goal)
            rows.append({
                "puzzle": number,
                "scramble_steps": "" if scramble is None else scramble,
                "goal": goal_name,
                "algorithm": result.algorithm,
                "found": "yes" if result.found else "no",
                "solution_length": result.path_length if result.found else "",
                "nodes_expanded": result.nodes_expanded,
                "nodes_generated": result.nodes_generated,
                "max_frontier": result.max_frontier,
                "time_seconds": round(result.elapsed_seconds, 4),
            })
            if verbose:
                print("  %-24s %s" % (result.algorithm, _row_summary(result)))

    if verbose:
        print("\n" + _table(rows))
    _write_csv(rows, csv_path)
    if verbose:
        print("\nResults written to %s" % csv_path)
    return rows

def _row_summary(result):
    if not result.found:
        return "no solution found (expanded %d nodes, %.3fs)" % (
            result.nodes_expanded, result.elapsed_seconds)
    return "moves=%-3d expanded=%-8d generated=%-8d max frontier=%-8d time=%.4fs" % (
        result.path_length, result.nodes_expanded, result.nodes_generated,
        result.max_frontier, result.elapsed_seconds)

def _table(rows):
    columns = [
        ("puzzle", "Puzzle", 6),
        ("algorithm", "Algorithm", 24),
        ("found", "Found", 5),
        ("solution_length", "Moves", 5),
        ("nodes_expanded", "Expanded", 10),
        ("nodes_generated", "Generated", 10),
        ("max_frontier", "Frontier", 9),
        ("time_seconds", "Time (s)", 9),
    ]
    header = "  ".join(title.ljust(width) for _, title, width in columns)
    rule = "  ".join("-" * width for _, _, width in columns)
    lines = [header, rule]
    for row in rows:
        lines.append("  ".join(str(row[key]).ljust(width) for key, _, width in columns))
    return "\n".join(lines)

def _write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_HEADER)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in CSV_HEADER})
