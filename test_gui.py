import unittest

try:
    import tkinter as tk
    TK_IMPORT_ERROR = None
except Exception as error:
    tk = None
    TK_IMPORT_ERROR = str(error)

def display_available():
    if tk is None:
        return False
    try:
        root = tk.Tk()
    except Exception:
        return False
    root.destroy()
    return True

@unittest.skipUnless(display_available(), "Tkinter or a display is not available")
class TestGui(unittest.TestCase):
    def setUp(self):
        import gui
        self.gui = gui
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = gui.PuzzleApp(self.root)

    def tearDown(self):
        self.root.destroy()

    def wait_for_search(self, limit=200):
        for _ in range(limit):
            self.root.update()
            if not self.app.busy:
                return
            self.root.after(20)
            self.root.update()

    def test_default_goal_and_algorithm(self):
        self.assertEqual(self.app.goal_name, "end")
        self.assertEqual(self.app.algorithm_key, "astar")
        self.assertEqual(self.app.start, self.gui.GOALS["end"])

    def test_goal_switch_resets_board(self):
        self.app.goal_var.set("middle")
        self.app._on_goal_change()
        self.assertEqual(self.app.goal_name, "middle")
        self.assertEqual(self.app.start, self.gui.GOALS["middle"])

    def test_scramble_then_solve_fills_both_rows(self):
        self.app.scramble()
        self.app.solve()
        self.wait_for_search()
        self.assertEqual(len(self.app.results), 2)
        for result in self.app.results.values():
            self.assertTrue(result.found)
        self.assertEqual(self.app.results["bfs"].path_length,
                         self.app.results["astar"].path_length)

    def test_solve_with_middle_goal(self):
        self.app.goal_var.set("middle")
        self.app._on_goal_change()
        self.app.scramble()
        self.app.solve()
        self.wait_for_search()
        self.assertTrue(self.app.results["astar"].found)
        final = self.app.start
        for _, nxt in self.app.results["astar"].solution:
            final = nxt
        self.assertEqual(final, self.gui.GOALS["middle"])

    def test_playback_steps_to_the_end(self):
        self.app.scramble()
        self.app.solve()
        self.wait_for_search()
        result = self.app.current_result
        self.assertIsNotNone(result)
        self.app._set_step(len(result.solution))
        self.assertEqual(self.app.index, len(result.solution))
        self.app._set_step(0)
        self.assertEqual(self.app.index, 0)

    def test_algorithm_switch_shows_that_run(self):
        self.app.scramble()
        self.app.solve()
        self.wait_for_search()
        self.app.algorithm_var.set("bfs")
        self.app._on_algorithm_change()
        self.assertEqual(self.app.current_result.algorithm, "BFS")

if __name__ == "__main__":
    unittest.main(verbosity=2)
