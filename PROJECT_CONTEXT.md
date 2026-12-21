# Project Context

## Project purpose and objectives

This is a student AI assignment that solves the classic 3x3 8-puzzle and compares breadth-first search (BFS) with A* using Manhattan distance. The code is intentionally kept simple, readable, and free of comments or docstrings so students can understand and explain every file directly by reading it.

## Project structure

- puzzle.py: defines GOAL_STATE (blank at bottom-right), MOVES, parse_board, format_board, get_neighbors, count_inversions, is_solvable, manhattan_distance, and make_random_puzzle.
- algorithms.py: defines build_path, bfs, and astar using plain dictionaries and standard library collections (deque and heapq).
- main.py: provides an interactive terminal menu with options to enter a puzzle, solve a random puzzle, compare BFS and A* across random puzzles, or quit.
- test_project.py: unittest suite covering puzzle rules, solvability, Manhattan distance, and verifying that BFS and A* produce valid shortest solutions with A* expanding fewer boards.
- README.md: short overview of the project files, how to run the program and tests, and a brief summary of BFS, A*, and solvability.
- .gitignore: ignores __pycache__/.

## Current status

Complete and verified. The project is simplified to focus solely on the core assignment (BFS vs A* with Manhattan distance on the standard 8-puzzle goal). All 10 unit tests pass and all 4 menu options in main.py ran cleanly.

## Completed work

- Rewrote puzzle.py (102 lines), algorithms.py (89 lines), main.py (146 lines), and test_project.py (112 lines) in straightforward student-level Python with zero comments and zero docstrings.
- Removed unused code and outdated generated files: compare.py, gui.py, test_gui.py, results.csv, results_middle.csv, results_all.csv, comparison_output.txt, comparison_output_middle.txt, and comparison_all_output.txt.
- Updated README.md to match the simplified project structure and commands.
- Verified with python3 test_project.py (10 passed in 0.779s) and an end-to-end smoke test of all main.py menu options.

## Pending work

None. If the course rubric turns out to require a graphical window, restore gui.py from git commit 15242c4 and strip it down to a basic Tkinter board.

## Important decisions

- Single standard goal board (1 2 3 4 5 6 7 8 0) instead of multiple goal layouts.
- Only BFS and A* (Manhattan distance) are kept; misplaced-tiles A*, greedy best-first, and IDDFS were removed.
- Single terminal menu interface in main.py instead of maintaining both a command-line argument parser and a Tkinter GUI.
- Terminal-only comparison summary with averages instead of a separate CSV comparison module and saved CSV/text result files.
- No comments or docstrings inside Python files; clarity comes from clear names and direct control flow.
- Plain dictionaries returned from bfs and astar instead of a dataclass and algorithm registry.
- Both bfs and astar check for GOAL_STATE when popping from the frontier so the two algorithms are easy to compare side by side.

## Technical constraints and requirements

- Python standard library only; no external dependencies.
- Source code must remain easy for a student group to read and explain without comments or docstrings.
- Keep puzzle rules accurate (legal moves, solvability check, optimal shortest solutions, step-by-step display).

## Tools and workflows being used

- Python 3 (tested with Python 3.14.10).
- unittest via python3 test_project.py.
- Git repository (original full version remains at commit 15242c4).

## Known problems and limitations

- Because the GUI was removed, projects that specifically require a graphical window would need to restore gui.py from git commit 15242c4 and simplify it.
- Unsolvable boards are rejected in main.py before searching; calling bfs directly on an unsolvable board searches all 181,440 reachable states before returning None.

## Next recommended action

Present or explain the four files directly; run python3 main.py for live demonstrations or python3 test_project.py to re-check correctness.
