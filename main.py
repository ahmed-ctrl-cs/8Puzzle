import argparse
import random
import sys

from algorithms import ALGORITHM_LABELS, ALGORITHMS, DEFAULT_ALGORITHMS
from compare import make_puzzles, run_comparison
from puzzle import (GOAL_LABELS, GOALS, board_string, goal_by_name,
                    inversion_count, is_solvable, manhattan_distance,
                    parse_state, random_solvable_state, state_to_text)

def print_solution(start, result, show_steps=True):
    print("\nAlgorithm: %s" % result.algorithm)
    if not result.found:
        print("No solution found. Nodes expanded: %d, time: %.4fs"
              % (result.nodes_expanded, result.elapsed_seconds))
        return
    print("Solution length : %d move%s" % (result.path_length,
                                           "" if result.path_length == 1 else "s"))
    print("Nodes expanded  : %d" % result.nodes_expanded)
    print("Nodes generated : %d" % result.nodes_generated)
    print("Max frontier    : %d" % result.max_frontier)
    print("Time            : %.4f seconds" % result.elapsed_seconds)

    if not show_steps:
        moves = " -> ".join(move for move, _ in result.solution)
        print("\nMoves: %s" % (moves or "(already solved)"))
        return

    print("\nStart:")
    print(board_string(start))
    for number, (move, nxt) in enumerate(result.solution, start=1):
        print("Step %d: move the blank %s" % (number, move.upper()))
        print(board_string(nxt))
    print("Goal reached in %d move%s." % (result.path_length,
                                         "" if result.path_length == 1 else "s"))

def describe_state(state, goal):
    print("Start state: %s" % state_to_text(state))
    print(board_string(state))
    print("Goal        : %s" % state_to_text(goal))
    print("Inversions  : %d (counted against the selected goal)"
          % inversion_count(state, goal))
    print("Solvable    : %s" % ("yes" if is_solvable(state, goal)
                                else "NO - this puzzle cannot be solved to that goal"))
    print("Manhattan   : %d (a lower bound on the moves needed)"
          % manhattan_distance(state, goal))

def cmd_solve(args):
    goal = goal_by_name(args.goal)
    if args.start:
        try:
            start = parse_state(args.start)
        except ValueError as error:
            print("Bad start state: %s" % error)
            return 1
    else:
        rng = random.Random(args.seed) if args.seed is not None else random.Random()
        start = random_solvable_state(args.scramble, rng, goal)

    describe_state(start, goal)
    if not is_solvable(start, goal):
        print("\nStopping: no sequence of moves can solve this puzzle to the chosen goal.")
        return 1

    keys = DEFAULT_ALGORITHMS if args.algorithm == "both" else (args.algorithm,)
    for key in keys:
        print_solution(start, ALGORITHMS[key](start, goal), show_steps=not args.quiet)
    return 0

def cmd_compare(args):
    goal = goal_by_name(args.goal)
    keys = tuple(ALGORITHMS) if args.all else tuple(args.algorithms)
    puzzles = make_puzzles(args.puzzles, scramble=args.scramble, seed=args.seed,
                           goal=goal)
    print("Goal: %s" % GOAL_LABELS[args.goal])
    print("Comparing %s on %d random solvable puzzles (scramble %d, seed %d)."
          % (" vs ".join(ALGORITHM_LABELS[k] for k in keys),
             len(puzzles), args.scramble, args.seed))
    run_comparison(puzzles, keys, csv_path=args.csv, scramble=args.scramble,
                   goal=goal, goal_name=args.goal)
    return 0

def cmd_interactive(_args):
    while True:
        print("\n=== 8-puzzle ===")
        print("1) Solve a puzzle I type in")
        print("2) Solve a random puzzle")
        print("3) Compare the algorithms on random puzzles")
        print("4) Quit")
        choice = input("Choice: ").strip()

        goal_name = "end"
        if choice in ("1", "2"):
            answer = input("Goal: [1] blank at the end, [2] blank in the middle (default 1): ").strip()
            goal_name = "middle" if answer == "2" else "end"
        goal = goal_by_name(goal_name)

        if choice == "1":
            text = input("Nine numbers, 0 for the blank (e.g. 1 2 3 4 5 6 7 8 0): ")
            try:
                start = parse_state(text)
            except ValueError as error:
                print("Bad state: %s" % error)
                continue
            describe_state(start, goal)
            if not is_solvable(start, goal):
                print("\nThis puzzle is not solvable to the chosen goal.")
                continue
            for key in DEFAULT_ALGORITHMS:
                print_solution(start, ALGORITHMS[key](start, goal))
        elif choice == "2":
            start = random_solvable_state(25, random.Random(), goal)
            describe_state(start, goal)
            for key in DEFAULT_ALGORITHMS:
                print_solution(start, ALGORITHMS[key](start, goal))
        elif choice == "3":
            count = input("How many puzzles? [5] ").strip() or "5"
            try:
                count = max(1, int(count))
            except ValueError:
                count = 5
            run_comparison(make_puzzles(count, goal=goal), DEFAULT_ALGORITHMS,
                           goal=goal, goal_name=goal_name)
        elif choice in ("4", "q", "quit"):
            print("Bye.")
            return 0
        else:
            print("Pick 1, 2, 3 or 4.")

def build_parser():
    parser = argparse.ArgumentParser(
        description="8-puzzle solver: BFS and A* (Manhattan distance), with a comparison mode.")
    sub = parser.add_subparsers(dest="command")

    solve = sub.add_parser("solve", help="solve one puzzle and print the steps")
    solve.add_argument("--start", help='start state, e.g. "1 2 3 4 5 6 0 7 8"')
    solve.add_argument("--random", action="store_true",
                       help="use a random solvable puzzle (the default when --start is omitted)")
    solve.add_argument("--goal", default="end", choices=sorted(GOALS),
                       help="goal configuration (default: end)")
    solve.add_argument("--scramble", type=int, default=25,
                       help="how many random moves to scramble a random puzzle (default 25)")
    solve.add_argument("--seed", type=int, default=None, help="seed for the random puzzle")
    solve.add_argument("--algorithm", default="both", choices=["both"] + list(ALGORITHMS),
                       help="which algorithm to run (default: both BFS and A*)")
    solve.add_argument("--quiet", action="store_true", help="metrics only, no step-by-step boards")
    solve.set_defaults(func=cmd_solve)

    compare = sub.add_parser("compare", help="compare algorithms on several puzzles")
    compare.add_argument("--puzzles", type=int, default=10, help="how many puzzles (default 10)")
    compare.add_argument("--goal", default="end", choices=sorted(GOALS),
                         help="goal configuration (default: end)")
    compare.add_argument("--scramble", type=int, default=25,
                         help="scramble depth for the puzzles (default 25)")
    compare.add_argument("--seed", type=int, default=1, help="seed, so the run is repeatable")
    compare.add_argument("--csv", default="results.csv", help="where to write the results CSV")
    compare.add_argument("--all", action="store_true",
                         help="also run the optional extra algorithms")
    compare.add_argument("--algorithms", nargs="+", default=list(DEFAULT_ALGORITHMS),
                         choices=list(ALGORITHMS), help="which algorithms to compare")
    compare.set_defaults(func=cmd_compare)

    menu = sub.add_parser("interactive", help="open the interactive menu")
    menu.set_defaults(func=cmd_interactive)

    return parser

def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        return cmd_interactive(args)
    return args.func(args)

if __name__ == "__main__":
    sys.exit(main())
