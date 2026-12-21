from algorithms import astar, bfs
from puzzle import (
    GOAL_STATE,
    count_inversions,
    format_board,
    is_solvable,
    make_random_puzzle,
    manhattan_distance,
    parse_board,
)


def print_result_summary(result):
    moves = len(result["steps"])
    expanded = result["nodes_expanded"]
    max_frontier = result["max_frontier"]
    seconds = result["time_seconds"]
    print(
        f"{result['algorithm']:<15} | moves: {moves:<2} | "
        f"expanded: {expanded:<6} | max frontier: {max_frontier:<6} | "
        f"time: {seconds:.4f}s"
    )


def print_solution_steps(start, result):
    steps = result["steps"]
    if len(steps) == 0:
        print("\nThe puzzle is already solved.")
        return

    print(f"\nSolution steps ({len(steps)} moves, from {result['algorithm']}):")
    print("Start:")
    print(format_board(start))
    for step_number, (move_name, board) in enumerate(steps, start=1):
        print(f"Step {step_number}: move blank {move_name}")
        print(format_board(board))


def solve_and_show(start):
    print("\nStart board:")
    print(format_board(start))
    print("Goal board:", " ".join(str(tile) for tile in GOAL_STATE))
    print("Inversions:", count_inversions(start))
    print("Manhattan distance:", manhattan_distance(start))

    if not is_solvable(start):
        print("Solvable: No. This board cannot reach the goal state.")
        return

    print("Solvable: Yes")
    bfs_result = bfs(start)
    astar_result = astar(start)

    print("\nComparison:")
    print_result_summary(bfs_result)
    print_result_summary(astar_result)

    bfs_moves = [move_name for move_name, _ in bfs_result["steps"]]
    if bfs_moves:
        print("\nBFS move list:", " -> ".join(bfs_moves))

    print_solution_steps(start, astar_result)


def compare_random_puzzles():
    text = input("How many random puzzles? [5]: ").strip()
    if text == "":
        count = 5
    else:
        try:
            count = int(text)
        except ValueError:
            print("Please enter a whole number.")
            return
        if count < 1:
            print("Please enter a number of 1 or higher.")
            return

    puzzles = []
    while len(puzzles) < count:
        board = make_random_puzzle(25)
        if board not in puzzles:
            puzzles.append(board)

    total_bfs_expanded = 0
    total_astar_expanded = 0
    total_bfs_time = 0.0
    total_astar_time = 0.0

    print("\nComparing BFS and A* (Manhattan) on random puzzles (25 scramble moves):")
    for number, board in enumerate(puzzles, start=1):
        bfs_result = bfs(board)
        astar_result = astar(board)

        total_bfs_expanded += bfs_result["nodes_expanded"]
        total_astar_expanded += astar_result["nodes_expanded"]
        total_bfs_time += bfs_result["time_seconds"]
        total_astar_time += astar_result["time_seconds"]

        board_text = " ".join(str(tile) for tile in board)
        print(f"\nPuzzle {number}: {board_text}")
        print_result_summary(bfs_result)
        print_result_summary(astar_result)

    print("\nAverages:")
    print(
        f"BFS             | avg expanded: {total_bfs_expanded / count:<8.1f} | "
        f"avg time: {total_bfs_time / count:.4f}s"
    )
    print(
        f"A* (Manhattan)  | avg expanded: {total_astar_expanded / count:<8.1f} | "
        f"avg time: {total_astar_time / count:.4f}s"
    )


def main():
    while True:
        print("\n=== 8-Puzzle: BFS vs A* (Manhattan) ===")
        print("1. Solve a puzzle you enter")
        print("2. Solve a random puzzle")
        print("3. Compare BFS and A* on random puzzles")
        print("4. Quit")
        choice = input("Choice: ").strip()

        if choice == "1":
            text = input("Enter 9 numbers (0 for blank), e.g. 1 2 3 4 5 6 0 7 8: ")
            try:
                start = parse_board(text)
            except ValueError as error:
                print("Invalid board:", error)
                continue
            solve_and_show(start)
        elif choice == "2":
            start = make_random_puzzle(25)
            solve_and_show(start)
        elif choice == "3":
            compare_random_puzzles()
        elif choice in ("4", "q", "quit"):
            print("Goodbye.")
            break
        else:
            print("Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
