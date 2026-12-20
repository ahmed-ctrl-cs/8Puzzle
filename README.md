# 8-Puzzle Solver: BFS vs A* (Manhattan distance)

An AI course project that solves the classic 8-puzzle: a 3x3 board with eight
numbered tiles and one empty square. The blank slides into a neighbouring
square and the aim is to reach a goal arrangement.

The project compares **two search algorithms**:

| Algorithm | Type | Optimal? | What guides it |
|---|---|---|---|
| **BFS** (breadth-first search) | uninformed | yes | nothing, it goes level by level |
| **A\*** with Manhattan distance | informed | yes | `f = g + h`, where `h` estimates the moves left |

Both are optimal, so both return a shortest solution. The interesting result is
how much less work A* does to get there.

Two goal configurations are supported and selectable everywhere:

| Name | Board | Blank |
|---|---|---|
| `end` | 1 2 3 / 4 5 6 / 7 8 _ | bottom-right |
| `middle` | 1 2 3 / 4 _ 5 / 6 7 8 | centre |

`screenshot.png` in this folder shows the graphical interface after a solve.

## Files

| File | What is inside |
|---|---|
| `puzzle.py` | state representation, legal moves, goal-aware solvability check (inversion count), the two heuristics, random puzzle generator, board printing |
| `algorithms.py` | `SearchResult`, BFS, A* (Manhattan), A* (misplaced tiles), Greedy Best-First, Iterative Deepening DFS, and the algorithm registry |
| `gui.py` | the Tkinter interface: board, goal and algorithm selectors, scramble, solve, playback, live metrics |
| `compare.py` | comparison mode: runs several algorithms on the same puzzles, prints a table, writes a CSV |
| `main.py` | the command-line interface |
| `test_project.py` | 20 self-checks (moves, both goals, solvability, heuristics, search results, CSV output) |
| `test_gui.py` | 6 checks that drive the interface (skipped automatically when Tkinter or a display is missing) |
| `results.csv`, `results_middle.csv` | comparison output for each goal |
| `results_all.csv` | output with the optional extra algorithms |

Only the Python standard library is used. Tested with Python 3.10; the code
should run on 3.8 or newer. The interface needs Tkinter, which comes with the
standard Windows and macOS Python installers and with the `python3-tk` package
on Linux.

## How to run

Graphical interface:

```bash
python3 gui.py            # normal window
python3 gui.py --demo     # scrambled board, solved at once (handy for a demo)
```

Command line:

```bash
# solve one puzzle with both algorithms, printing the board at every step
python3 main.py solve --start "1 2 3 4 5 6 0 7 8"

# solve a random solvable puzzle (25 random moves away from the goal)
python3 main.py solve --random --seed 42

# the second goal configuration
python3 main.py solve --start "1 2 3 4 5 6 0 7 8" --goal middle

# metrics only
python3 main.py solve --random --quiet

# comparison of both algorithms on 10 random puzzles, writes results.csv
python3 main.py compare --puzzles 10 --seed 1

# the same comparison against the middle goal
python3 main.py compare --puzzles 10 --seed 1 --goal middle --csv results_middle.csv

# include the optional extra algorithms
python3 main.py compare --puzzles 5 --all

# no arguments opens a small text menu
python3 main.py
```

Tests:

```bash
python3 test_project.py
python3 test_gui.py      # needs a display; skipped otherwise
```

## Using the interface

1. Pick a goal: blank at the end, or blank in the middle.
2. Press **Scramble** for a random puzzle, or **Reset** to go back to the goal.
3. Press **Solve**. Both algorithms run on the same board.
4. The right panel shows the current run (moves, nodes expanded, time) and a
   table with both algorithms for that board.
5. Walk the solution with **Prev**, **Next**, **Play**, and the speed slider.
   Tiles that are already in their goal square are tinted green.
6. The algorithm selector chooses which of the two solutions is played back.

## The metrics

* **Moves**: length of the solution, in blank moves.
* **Nodes expanded**: how many states were taken off the frontier and examined.
  This is the main measure of search effort.
* **Nodes generated**: how many states were created and put on the frontier.
* **Max frontier**: the largest the frontier ever grew, roughly the memory cost.
* **Time (s)**: wall-clock time for the search. It varies a little between runs
  and machines, so compare the ratios rather than the milliseconds.

## Results

### Goal "end" (10 random solvable puzzles, scramble depth 25, seed 1)

Full table in `results.csv`.

| Puzzle | Moves | BFS nodes expanded | A* nodes expanded | BFS time | A* time |
|---:|---:|---:|---:|---:|---:|
| 1 | 23 | 86,693 | 818 | 0.184 s | 0.0048 s |
| 2 | 23 | 84,670 | 1,997 | 0.162 s | 0.0129 s |
| 3 | 9 | 197 | 12 | 0.0003 s | 0.0001 s |
| 4 | 17 | 10,513 | 92 | 0.020 s | 0.0006 s |
| 5 | 19 | 21,876 | 318 | 0.041 s | 0.0019 s |
| 6 | 19 | 27,744 | 290 | 0.051 s | 0.0018 s |
| 7 | 17 | 9,628 | 167 | 0.017 s | 0.0010 s |
| 8 | 21 | 43,669 | 804 | 0.080 s | 0.0047 s |
| 9 | 17 | 10,724 | 281 | 0.020 s | 0.0016 s |
| 10 | 17 | 11,517 | 184 | 0.020 s | 0.0011 s |
| **Average** | - | **30,723** | **496** | **0.060 s** | **0.0030 s** |

### Goal "middle" (same settings, `results_middle.csv`)

| Puzzle | Moves | BFS nodes expanded | A* nodes expanded | BFS time | A* time |
|---:|---:|---:|---:|---:|---:|
| 1 | 19 | 24,997 | 421 | 0.049 s | 0.0028 s |
| 2 | 19 | 26,657 | 321 | 0.053 s | 0.0020 s |
| 3 | 15 | 4,629 | 72 | 0.009 s | 0.0005 s |
| 4 | 19 | 21,266 | 252 | 0.039 s | 0.0015 s |
| 5 | 21 | 50,251 | 785 | 0.096 s | 0.0046 s |
| 6 | 17 | 10,391 | 235 | 0.019 s | 0.0015 s |
| 7 | 17 | 11,087 | 178 | 0.021 s | 0.0010 s |
| 8 | 11 | 664 | 36 | 0.0011 s | 0.0002 s |
| 9 | 17 | 11,242 | 203 | 0.022 s | 0.0012 s |
| 10 | 11 | 607 | 18 | 0.0011 s | 0.0001 s |
| **Average** | - | **16,179** | **252** | **0.031 s** | **0.0015 s** |

What the two tables say:

* Both algorithms returned the same solution length on every puzzle, for both
  goals. That is expected: both are optimal.
* On the "end" goal A* expanded about 62 times fewer states (98.4% less work)
  and ran about 20 times faster. On the "middle" goal the ratio is 64 times
  fewer states and 20 times faster.
* The absolute numbers depend on the puzzles, not on the goal: some puzzles are
  simply further from the goal than others.
* On the hardest 8-puzzle state (`8 6 7 2 5 4 3 0 1`, shortest solution 31 moves)
  BFS expands 181,347 states and A* expands 21,198. That is still 8.5x fewer,
  but a much smaller gap, because that state is unusually far from the goal and
  the Manhattan estimate is weak there (21 against the true 31).

### Why A* explores so much less

BFS has no idea where the goal is. It expands every state at depth 1, then every
state at depth 2, and so on, so it examines most of the reachable state space
before it happens to touch the goal. For a 23-move puzzle that is tens of
thousands of states.

A* orders the frontier by `f = g + h`. `g` keeps it honest (the cost already
paid), and `h`, the Manhattan distance, points it towards the goal. States far
from the goal get a high `f` and wait at the back of the queue, so many of them
are never expanded at all. Because the Manhattan distance never overestimates
the remaining distance, A* still guarantees that the first solution it pops is
a shortest one.

Both are optimal; only one of them uses information about the problem.

## The optional extra algorithms

The assignment asks for two algorithms. Three more are included because they
make good discussion material (`python3 main.py compare --puzzles 3 --all`,
output in `results_all.csv`):

| Algorithm | Optimal? | What it showed on the same puzzles |
|---|---|---|
| A* with **misplaced tiles** | yes | Correct, but expands 12,728 states where A* with Manhattan expands 818: a weaker heuristic gives much weaker guidance. |
| **Greedy best-first** (order by `h` only) | no | Fast and few nodes, but returned a 53-move solution where the optimum was 23. Dropping `g` loses optimality. |
| **Iterative deepening DFS** (depth limit 30) | yes | Finds the same shortest solution with almost no memory (frontier of 24 states), but repeats work at every depth: about 2 million expansions. |

## Solvability, and why the goal matters

Only half of the 9!/2 = 181,440 arrangements can be reached from a given goal.
The test is the **inversion count**: count the tile pairs that are in the wrong
order, ignoring the blank. If the count is even, the puzzle is solvable.

The count is measured **against the selected goal**: every tile is relabelled by
the square it occupies in that goal before counting. With the "end" goal that
relabelling changes nothing, because the tiles are in natural order. With the
"middle" goal the labels still come out in the same relative order, so both
goals accept exactly the same set of puzzles.

The blank's own position does not enter the rule, and that is not an oversight.
On a board with an odd width (3), a vertical move shifts a tile past exactly two
others, so the parity of the count never changes wherever the blank sits. The
15-puzzle (even width) is the case that needs the extra blank-row term.

The program checks solvability before searching and refuses a puzzle that cannot
reach the chosen goal, instead of searching forever.

## Notes for the discussion

* **Why is BFS optimal?** Every move costs 1, so BFS reaches each state by the
  fewest moves possible, and it reaches the goal the first time the goal appears.
* **Why is Manhattan distance admissible?** One move changes one tile's
  Manhattan distance by exactly 1, so the total can drop by at most 1 per move.
  The estimate can never exceed the real remaining distance.
* **Why is A* still not "fast" in general?** It is exponential in the worst
  case; it just expands far fewer states than BFS in practice.
* **What does the frontier tell us?** BFS keeps tens of thousands of states in
  memory at once, A* keeps hundreds. For larger puzzles that memory difference
  is often the real limit.
* **Why does the second goal change so little?** The state space is the same
  size and the same parity rule applies; only the target board moves.

The source files carry no comments; this README is the explanation, and the
function and variable names are chosen to be readable on their own.
