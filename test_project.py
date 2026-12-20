import os
import random
import tempfile
import unittest

from algorithms import ALGORITHMS, astar, bfs, iddfs
from compare import make_puzzles, run_comparison
from puzzle import (GOAL_BLANK_END, GOAL_BLANK_MIDDLE, GOALS, GOAL_STATE,
                    inversion_count, is_solvable, manhattan_distance,
                    misplaced_tiles, neighbours, parse_state,
                    random_solvable_state)

HARDEST = (8, 6, 7, 2, 5, 4, 3, 0, 1)
UNSOLVABLE = (1, 2, 3, 4, 5, 6, 8, 7, 0)

def replay(start, solution):
    state = start
    for move, expected_next in solution:
        options = dict(neighbours(state))
        assert move in options, "move %r is not legal in %s" % (move, state)
        state = options[move]
        assert state == expected_next, "solution step does not match the move"
    return state

class TestPuzzleBasics(unittest.TestCase):
    def test_both_goals_defined(self):
        self.assertEqual(GOALS["end"], GOAL_BLANK_END)
        self.assertEqual(GOALS["middle"], GOAL_BLANK_MIDDLE)
        self.assertEqual(GOAL_STATE, GOAL_BLANK_END)
        self.assertEqual(GOAL_BLANK_MIDDLE.index(0), 4)

    def test_goals_are_solvable_to_themselves(self):
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            self.assertTrue(is_solvable(goal, goal))
            self.assertEqual(inversion_count(goal, goal), 0)

    def test_goals_reach_each_other(self):
        result = bfs(GOAL_BLANK_MIDDLE, GOAL_BLANK_END)
        self.assertTrue(result.found)
        self.assertGreater(result.path_length, 0)
        self.assertEqual(replay(GOAL_BLANK_MIDDLE, result.solution), GOAL_BLANK_END)

    def test_solvability_rule_for_both_goals(self):
        self.assertTrue(is_solvable(HARDEST, GOAL_BLANK_END))
        self.assertFalse(is_solvable(UNSOLVABLE, GOAL_BLANK_END))
        self.assertFalse(is_solvable(UNSOLVABLE, GOAL_BLANK_MIDDLE))

    def test_inversion_count_is_goal_relative(self):

        self.assertEqual(inversion_count(GOAL_BLANK_MIDDLE), 0)

        one_move = (1, 2, 3, 4, 7, 5, 6, 0, 8)
        self.assertTrue(is_solvable(one_move, GOAL_BLANK_MIDDLE))
        self.assertEqual(bfs(one_move, GOAL_BLANK_MIDDLE).path_length, 1)

    def test_solvability_survives_moves(self):
        rng = random.Random(4)
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            state = random_solvable_state(15, rng, goal)
            for _, nxt in neighbours(state):
                self.assertEqual(is_solvable(nxt, goal), is_solvable(state, goal))

    def test_parse_state(self):
        self.assertEqual(parse_state("1 2 3 4 5 6 7 8 0"), GOAL_BLANK_END)
        self.assertEqual(parse_state("1,2,3,4,5,6,7,8,0"), GOAL_BLANK_END)
        self.assertEqual(parse_state("123456780"), GOAL_BLANK_END)
        with self.assertRaises(ValueError):
            parse_state("1 2 3")

    def test_neighbour_counts(self):
        self.assertEqual(len(neighbours(GOAL_BLANK_END)), 2)
        self.assertEqual(len(neighbours(GOAL_BLANK_MIDDLE)), 4)

    def test_random_puzzles_are_solvable(self):
        rng = random.Random(7)
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            for _ in range(10):
                state = random_solvable_state(20, rng, goal)
                self.assertTrue(is_solvable(state, goal))

class TestHeuristics(unittest.TestCase):
    def test_heuristics_are_zero_at_the_goal(self):
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            self.assertEqual(manhattan_distance(goal, goal), 0)
            self.assertEqual(misplaced_tiles(goal, goal), 0)

    def test_manhattan_known_values(self):
        self.assertEqual(manhattan_distance((2, 1, 3, 4, 5, 6, 7, 8, 0),
                                            GOAL_BLANK_END), 2)
        self.assertEqual(manhattan_distance((0, 2, 3, 4, 5, 6, 7, 8, 1),
                                            GOAL_BLANK_END), 4)

    def test_heuristics_never_overestimate(self):
        rng = random.Random(11)
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            for _ in range(5):
                state = random_solvable_state(12, rng, goal)
                true_distance = bfs(state, goal).path_length
                self.assertLessEqual(manhattan_distance(state, goal), true_distance)
                self.assertLessEqual(misplaced_tiles(state, goal), true_distance)

class TestSearch(unittest.TestCase):
    def test_bfs_finds_shortest_on_hardest(self):
        result = bfs(HARDEST, GOAL_BLANK_END)
        self.assertTrue(result.found)
        self.assertEqual(result.path_length, 31)
        self.assertEqual(replay(HARDEST, result.solution), GOAL_BLANK_END)

    def test_astar_matches_bfs_length_but_expands_less(self):
        bfs_result = bfs(HARDEST, GOAL_BLANK_END)
        astar_result = astar(HARDEST, GOAL_BLANK_END)
        self.assertTrue(astar_result.found)
        self.assertEqual(astar_result.path_length, bfs_result.path_length)
        self.assertEqual(replay(HARDEST, astar_result.solution), GOAL_BLANK_END)
        self.assertLess(astar_result.nodes_expanded, bfs_result.nodes_expanded)

    def test_every_algorithm_returns_a_valid_solution(self):
        rng = random.Random(3)
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            for _ in range(2):
                state = random_solvable_state(18, rng, goal)
                for key, run in ALGORITHMS.items():
                    if key == "iddfs":
                        continue
                    result = run(state, goal)
                    self.assertTrue(result.found,
                                    "%s failed on %s with goal %s" % (key, state, goal))
                    self.assertEqual(replay(state, result.solution), goal,
                                     "%s returned an invalid solution" % key)

    def test_second_goal_full_comparison(self):
        rng = random.Random(9)
        for _ in range(3):
            state = random_solvable_state(20, rng, GOAL_BLANK_MIDDLE)
            bfs_result = bfs(state, GOAL_BLANK_MIDDLE)
            astar_result = astar(state, GOAL_BLANK_MIDDLE)
            self.assertTrue(bfs_result.found)
            self.assertEqual(bfs_result.path_length, astar_result.path_length)
            self.assertEqual(replay(state, astar_result.solution), GOAL_BLANK_MIDDLE)
            self.assertLess(astar_result.nodes_expanded, bfs_result.nodes_expanded)

    def test_iddfs_solves_a_short_puzzle_for_both_goals(self):
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            state = random_solvable_state(8, random.Random(5), goal)
            result = iddfs(state, goal, max_depth=30)
            self.assertTrue(result.found)
            self.assertEqual(replay(state, result.solution), goal)
            self.assertEqual(result.path_length, bfs(state, goal).path_length)

    def test_already_solved_puzzle(self):
        for goal in (GOAL_BLANK_END, GOAL_BLANK_MIDDLE):
            result = bfs(goal, goal)
            self.assertTrue(result.found)
            self.assertEqual(result.path_length, 0)

class TestComparisonMode(unittest.TestCase):
    def test_puzzles_are_solvable_for_the_chosen_goal(self):
        puzzles = make_puzzles(5, scramble=15, seed=2, goal=GOAL_BLANK_MIDDLE)
        self.assertEqual(len(puzzles), 5)
        for state in puzzles:
            self.assertTrue(is_solvable(state, GOAL_BLANK_MIDDLE))

    def test_csv_is_written_for_both_goals(self):
        for name, goal in (("end", GOAL_BLANK_END), ("middle", GOAL_BLANK_MIDDLE)):
            puzzles = make_puzzles(2, scramble=12, seed=5, goal=goal)
            handle, path = tempfile.mkstemp(suffix=".csv")
            os.close(handle)
            try:
                rows = run_comparison(puzzles, ("bfs", "astar"), csv_path=path,
                                      verbose=False, scramble=12, goal=goal,
                                      goal_name=name)
                self.assertEqual(len(rows), 4)
                with open(path, encoding="utf-8") as file:
                    lines = file.read().strip().splitlines()
                self.assertEqual(len(lines), 5)
                self.assertIn(name, lines[1])
            finally:
                os.remove(path)

if __name__ == "__main__":
    unittest.main(verbosity=2)
