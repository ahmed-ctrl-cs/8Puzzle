import random
import unittest

from algorithms import astar, bfs
from puzzle import (
    GOAL_STATE,
    count_inversions,
    get_neighbors,
    is_solvable,
    make_random_puzzle,
    manhattan_distance,
    parse_board,
)

HARDEST_PUZZLE = (8, 6, 7, 2, 5, 4, 3, 0, 1)
UNSOLVABLE_PUZZLE = (1, 2, 3, 4, 5, 6, 8, 7, 0)


def follow_solution(start, steps):
    current = start
    for move_name, expected_board in steps:
        legal_moves = dict(get_neighbors(current))
        if move_name not in legal_moves:
            raise AssertionError(f"Illegal move {move_name} from {current}")
        current = legal_moves[move_name]
        if current != expected_board:
            raise AssertionError(f"Board after {move_name} did not match solution step")
    return current


class TestPuzzleRules(unittest.TestCase):
    def test_goal_is_solvable(self):
        self.assertEqual(count_inversions(GOAL_STATE), 0)
        self.assertTrue(is_solvable(GOAL_STATE))

    def test_solvability_check(self):
        self.assertTrue(is_solvable(HARDEST_PUZZLE))
        self.assertFalse(is_solvable(UNSOLVABLE_PUZZLE))

    def test_solvability_stays_same_after_legal_moves(self):
        random.seed(4)
        for _ in range(5):
            board = make_random_puzzle(20)
            for _, next_board in get_neighbors(board):
                self.assertEqual(is_solvable(next_board), is_solvable(board))

    def test_legal_neighbor_counts(self):
        self.assertEqual(len(get_neighbors(GOAL_STATE)), 2)
        center_blank = (1, 2, 3, 4, 0, 5, 6, 7, 8)
        self.assertEqual(len(get_neighbors(center_blank)), 4)

    def test_parse_board(self):
        self.assertEqual(parse_board("1 2 3 4 5 6 7 8 0"), GOAL_STATE)
        self.assertEqual(parse_board("1,2,3,4,5,6,7,8,0"), GOAL_STATE)
        with self.assertRaises(ValueError):
            parse_board("1 2 3")
        with self.assertRaises(ValueError):
            parse_board("1 2 3 4 5 6 7 7 0")
        with self.assertRaises(ValueError):
            parse_board("1 2 3 4 5 6 7 x 0")

    def test_random_puzzles_are_solvable(self):
        random.seed(10)
        for _ in range(10):
            board = make_random_puzzle(25)
            self.assertTrue(is_solvable(board))

    def test_manhattan_distance(self):
        self.assertEqual(manhattan_distance(GOAL_STATE), 0)
        self.assertEqual(manhattan_distance((2, 1, 3, 4, 5, 6, 7, 8, 0)), 2)
        self.assertEqual(manhattan_distance((0, 2, 3, 4, 5, 6, 7, 8, 1)), 4)

        random.seed(11)
        for _ in range(5):
            board = make_random_puzzle(12)
            shortest_moves = len(bfs(board)["steps"])
            self.assertLessEqual(manhattan_distance(board), shortest_moves)


class TestSearchAlgorithms(unittest.TestCase):
    def test_already_solved_board(self):
        bfs_result = bfs(GOAL_STATE)
        astar_result = astar(GOAL_STATE)
        self.assertEqual(bfs_result["steps"], [])
        self.assertEqual(astar_result["steps"], [])

    def test_hardest_puzzle_shortest_solution(self):
        bfs_result = bfs(HARDEST_PUZZLE)
        astar_result = astar(HARDEST_PUZZLE)

        self.assertEqual(len(bfs_result["steps"]), 31)
        self.assertEqual(len(astar_result["steps"]), 31)
        self.assertEqual(follow_solution(HARDEST_PUZZLE, bfs_result["steps"]), GOAL_STATE)
        self.assertEqual(follow_solution(HARDEST_PUZZLE, astar_result["steps"]), GOAL_STATE)
        self.assertLess(astar_result["nodes_expanded"], bfs_result["nodes_expanded"])

    def test_random_puzzles_return_valid_shortest_solutions(self):
        random.seed(7)
        for _ in range(5):
            board = make_random_puzzle(20)
            bfs_result = bfs(board)
            astar_result = astar(board)

            self.assertEqual(follow_solution(board, bfs_result["steps"]), GOAL_STATE)
            self.assertEqual(follow_solution(board, astar_result["steps"]), GOAL_STATE)
            self.assertEqual(len(bfs_result["steps"]), len(astar_result["steps"]))
            if len(bfs_result["steps"]) > 0:
                self.assertLess(astar_result["nodes_expanded"], bfs_result["nodes_expanded"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
