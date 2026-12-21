# 8-Puzzle Solver: BFS vs A* (Manhattan Distance)

A student project that solves the classic 8-puzzle and compares breadth-first search (BFS) with A* using Manhattan distance.

The goal board is always:

```
+---+---+---+
| 1 | 2 | 3 |
+---+---+---+
| 4 | 5 | 6 |
+---+---+---+
| 7 | 8 |   |
+---+---+---+
```

Only the Python standard library is used. No extra packages are needed.

## Files

- puzzle.py: standard goal board, board parsing and printing, legal moves, inversion count and solvability check, Manhattan distance, and random solvable puzzle generation.
- algorithms.py: BFS, A* with Manhattan distance, and the shared path builder.
- main.py: simple text menu to solve a puzzle you enter, solve a random puzzle, or compare BFS and A* across random puzzles.
- test_project.py: unit tests for the puzzle rules and for checking that BFS and A* return valid shortest solutions.

## How to run

Run the program:

```bash
python3 main.py
```

Run the tests:

```bash
python3 test_project.py
```

## How the comparison works

- BFS uses a queue and explores boards level by level, so the first time it reaches the goal it has found a shortest solution.
- A* uses a priority queue ordered by moves made so far plus Manhattan distance to the goal. Because Manhattan distance never overestimates the real remaining moves, A* also finds a shortest solution while expanding far fewer boards.
- Before searching, the program counts inversions (tile pairs in the wrong order, ignoring the blank). If the count is even, the puzzle can reach the goal board.
