import argparse
import queue
import threading
import tkinter as tk
from tkinter import ttk

from algorithms import ALGORITHMS
from puzzle import (GOAL_LABELS, GOALS, is_solvable, random_solvable_state,
                    state_to_text)

BG = "#eef1f5"
CARD = "#ffffff"
BORDER = "#cfd6e0"
INK = "#1b2430"
MUTED = "#5b6675"
ACCENT = "#1f6feb"
ACCENT_DARK = "#1552bd"
TILE = "#ffffff"
TILE_HOME = "#e2f2e6"
TILE_BORDER = "#c2cbd8"
CANVAS_BG = "#ffffff"

BOARD = 390
BOARD_PAD = 14
GAP = 10
CELL = (BOARD - 2 * BOARD_PAD - 2 * GAP) / 3.0

FONT = "DejaVu Sans"
DEMO_START = (2, 0, 8, 4, 5, 1, 7, 6, 3)

class PuzzleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("8-Puzzle Solver: BFS vs A*")
        self.root.configure(bg=BG)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1100, max(760, screen_w - 60))
        win_h = min(860, max(560, screen_h - 110))
        self.root.geometry("%dx%d+%d+%d" % (win_w, win_h, max(0, (screen_w - win_w) // 2), max(0, (screen_h - win_h) // 2)))
        self.root.minsize(720, 520)
        self.root.resizable(True, True)

        self.goal_name = "end"
        self.algorithm_key = "astar"
        self.start = GOALS[self.goal_name]
        self.results = {}
        self.current_result = None
        self.index = 0
        self.playing = False
        self.busy = False
        self.demo_mode = False
        self.messages = queue.Queue()

        self._build_styles()
        self._build_layout()
        self.draw(self.start)
        self._refresh_current_run()
        self._set_status("Ready. Scramble the board, or type a puzzle in the terminal version.")

    def _build_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TButton", font=(FONT, 10), padding=(12, 7),
                        background=CARD, foreground=INK, borderwidth=1)
        style.map("TButton", background=[("active", "#e7ecf3")])
        style.configure("Primary.TButton", font=(FONT, 10, "bold"),
                        background=ACCENT, foreground="white", padding=(16, 8))
        style.map("Primary.TButton",
                  background=[("active", ACCENT_DARK), ("disabled", "#a8bde6")],
                  foreground=[("disabled", "#f2f5fb")])
        style.configure("TRadiobutton", font=(FONT, 10), background=CARD,
                        foreground=INK)
        style.map("TRadiobutton", background=[("active", CARD)])

    def _build_layout(self):
        outer = tk.Frame(self.root, bg=BG)
        outer.pack(fill="both", expand=True)
        scrollbar = ttk.Scrollbar(outer, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        scroller = tk.Canvas(outer, bg=BG, highlightthickness=0,
                             yscrollcommand=scrollbar.set)
        scroller.pack(side="left", fill="both", expand=True)
        scrollbar.configure(command=scroller.yview)
        body = tk.Frame(scroller, bg=BG)
        body_window = scroller.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda event: scroller.configure(scrollregion=scroller.bbox("all")))
        scroller.bind("<Configure>", lambda event: scroller.itemconfigure(body_window, width=event.width))
        self.root.bind_all("<Button-4>", lambda event: scroller.yview_scroll(-2, "units"))
        self.root.bind_all("<Button-5>", lambda event: scroller.yview_scroll(2, "units"))
        self.root.bind_all("<MouseWheel>", lambda event: scroller.yview_scroll(int(-event.delta / 120), "units"))
        self._scroller = scroller

        header = tk.Frame(body, bg=BG)
        header.pack(fill="x", padx=26, pady=(20, 12))
        tk.Label(header, text="8-Puzzle Solver", bg=BG, fg=INK,
                 font=(FONT, 22, "bold")).pack(anchor="w")
        tk.Label(header, text="Breadth-first search against A* with the Manhattan distance",
                 bg=BG, fg=MUTED, font=(FONT, 11)).pack(anchor="w", pady=(2, 0))

        container = tk.Frame(body, bg=BG)
        container.pack(fill="both", expand=True, padx=26)
        container.columnconfigure(0, minsize=BOARD + 2)
        container.columnconfigure(1, weight=1)

        left = tk.Frame(container, bg=BG)
        left.grid(row=0, column=0, sticky="n")
        right = tk.Frame(container, bg=BG)
        right.grid(row=0, column=1, sticky="nsew", padx=(20, 0))

        board_card = tk.Frame(left, bg=CARD, highlightbackground=BORDER,
                              highlightthickness=1)
        board_card.pack()
        self.canvas = tk.Canvas(board_card, width=BOARD, height=BOARD,
                                bg=CANVAS_BG, highlightthickness=0)
        self.canvas.pack()

        self._build_controls(left)
        self._build_current_run(right)
        self._build_table(right)
        self._build_playback(right)
        self._build_notes(right)

        self.status = tk.Label(body, text="", bg=BG, fg=MUTED,
                               font=(FONT, 10), anchor="w")
        self.status.pack(fill="x", padx=26, pady=(10, 14))

    def _card(self, parent, title):
        outer = tk.Frame(parent, bg=CARD, highlightbackground=BORDER,
                         highlightthickness=1)
        inner = tk.Frame(outer, bg=CARD)
        inner.pack(fill="both", expand=True, padx=14, pady=12)
        tk.Label(inner, text=title, bg=CARD, fg=MUTED,
                 font=(FONT, 9, "bold")).pack(anchor="w")
        return inner

    def _on_goal_change(self):
        self.goal_name = self.goal_var.get()
        self.reset()

    def _on_algorithm_change(self):
        self.algorithm_key = self.algorithm_var.get()
        self.playing = False
        self.play_button.configure(text="Play")
        self.current_result = self.results.get(self.algorithm_key)
        self._refresh_current_run()
        if self.current_result is not None:
            self._set_step(0)
        else:
            self.draw(self.start)

    def _build_controls(self, parent):
        card = self._card(parent, "SETTINGS")
        card.master.pack(fill="x", pady=(14, 0))

        tk.Label(card, text="Goal state", bg=CARD, fg=INK,
                 font=(FONT, 10, "bold")).pack(anchor="w", pady=(6, 2))
        self.goal_var = tk.StringVar(value=self.goal_name)
        for name in ("end", "middle"):
            ttk.Radiobutton(card, text=GOAL_LABELS[name], value=name,
                            variable=self.goal_var,
                            command=self._on_goal_change).pack(anchor="w", pady=1)

        tk.Label(card, text="Algorithm", bg=CARD, fg=INK,
                 font=(FONT, 10, "bold")).pack(anchor="w", pady=(10, 2))
        self.algorithm_var = tk.StringVar(value=self.algorithm_key)
        for key, label in (("bfs", "BFS"), ("astar", "A* (Manhattan)")):
            ttk.Radiobutton(card, text=label, value=key,
                            variable=self.algorithm_var,
                            command=self._on_algorithm_change).pack(anchor="w", pady=1)

        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(fill="x", pady=(14, 2))
        self.scramble_button = ttk.Button(buttons, text="Scramble",
                                          command=self.scramble)
        self.scramble_button.pack(side="left")
        self.solve_button = ttk.Button(buttons, text="Solve", style="Primary.TButton",
                                       command=self.solve)
        self.solve_button.pack(side="left", padx=8)
        self.reset_button = ttk.Button(buttons, text="Reset", command=self.reset)
        self.reset_button.pack(side="left")

    def _build_current_run(self, parent):
        card = self._card(parent, "CURRENT RUN")
        card.master.pack(fill="x")
        self.run_title = tk.Label(card, text="No run yet", bg=CARD, fg=INK,
                                  font=(FONT, 13, "bold"))
        self.run_title.pack(anchor="w", pady=(4, 8))

        stats = tk.Frame(card, bg=CARD)
        stats.pack(fill="x")
        self.stat_values = {}
        for column, (key, title) in enumerate((("moves", "Moves"),
                                               ("expanded", "Nodes expanded"),
                                               ("time", "Time"))):
            block = tk.Frame(stats, bg=CARD)
            block.grid(row=0, column=column, sticky="w", padx=(0, 28))
            tk.Label(block, text=title, bg=CARD, fg=MUTED,
                     font=(FONT, 9)).pack(anchor="w")
            value = tk.Label(block, text="-", bg=CARD, fg=INK,
                             font=(FONT, 20, "bold"))
            value.pack(anchor="w")
            self.stat_values[key] = value

        self.step_label = tk.Label(card, text="Step 0 of 0", bg=CARD, fg=MUTED,
                                   font=(FONT, 10))
        self.step_label.pack(anchor="w", pady=(10, 0))

    def _build_table(self, parent):
        card = self._card(parent, "BOTH ALGORITHMS ON THIS PUZZLE")
        card.master.pack(fill="x", pady=(14, 0))
        grid = tk.Frame(card, bg=CARD)
        grid.pack(fill="x", pady=(6, 0))
        headers = ("Algorithm", "Moves", "Expanded", "Time")
        for column, title in enumerate(headers):
            tk.Label(grid, text=title, bg=CARD, fg=MUTED, font=(FONT, 9),
                     anchor="w").grid(row=0, column=column, sticky="w",
                                      padx=(0, 22), pady=(0, 6))
        self.table_cells = {}
        for row, key in enumerate(("bfs", "astar"), start=1):
            name = "BFS" if key == "bfs" else "A* (Manhattan)"
            tk.Label(grid, text=name, bg=CARD, fg=INK,
                     font=(FONT, 11, "bold"), anchor="w").grid(
                row=row, column=0, sticky="w", padx=(0, 22), pady=3)
            cells = []
            for column in range(1, 4):
                label = tk.Label(grid, text="-", bg=CARD, fg=INK,
                                 font=(FONT, 11), anchor="w")
                label.grid(row=row, column=column, sticky="w", padx=(0, 22), pady=3)
                cells.append(label)
            self.table_cells[key] = cells

    def _build_playback(self, parent):
        card = self._card(parent, "PLAYBACK")
        card.master.pack(fill="x", pady=(14, 0))

        buttons = tk.Frame(card, bg=CARD)
        buttons.pack(fill="x", pady=(6, 8))
        self.prev_button = ttk.Button(buttons, text="< Prev", width=8,
                                      command=self._prev_step)
        self.prev_button.pack(side="left")
        self.play_button = ttk.Button(buttons, text="Play", width=9,
                                      command=self._toggle_play, style="Primary.TButton")
        self.play_button.pack(side="left", padx=8)
        self.next_button = ttk.Button(buttons, text="Next >", width=8,
                                      command=self._next_step)
        self.next_button.pack(side="left")

        speed = tk.Frame(card, bg=CARD)
        speed.pack(fill="x", pady=(4, 0))
        tk.Label(speed, text="Speed", bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(side="left")
        self.speed = tk.Scale(speed, from_=1, to=10, orient="horizontal",
                              showvalue=False, length=170, bg=CARD,
                              troughcolor="#dde3ec", highlightthickness=0,
                              sliderrelief="flat", activebackground=ACCENT)
        self.speed.set(6)
        self.speed.pack(side="left", padx=8)
        tk.Label(speed, text="slow  ...  fast", bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(side="left")

    def _build_notes(self, parent):
        card = self._card(parent, "WHY A* EXPANDS FEWER STATES")
        card.master.pack(fill="x", pady=(14, 0))
        lines = (
            "BFS expands every state level by level, so it visits tens of "
            "thousands of boards before it happens to reach the goal.",
            "A* orders the frontier by f = g + h, where h is the Manhattan "
            "distance. Boards that are far from the goal wait at the back of "
            "the queue, so most of them are never expanded at all.",
            "Both are optimal, so both return a shortest solution. The "
            "difference is how much of the search space each one has to look at.",
        )
        for line in lines:
            tk.Label(card, text=line, bg=CARD, fg=MUTED, font=(FONT, 10),
                     wraplength=520, justify="left").pack(anchor="w", pady=(4, 0))

    def draw(self, state):
        self.canvas.delete("all")
        goal = GOALS[self.goal_name]
        for index, tile in enumerate(state):
            row, column = divmod(index, 3)
            x0 = BOARD_PAD + column * (CELL + GAP)
            y0 = BOARD_PAD + row * (CELL + GAP)
            if tile == 0:
                self.canvas.create_rectangle(x0, y0, x0 + CELL, y0 + CELL,
                                             fill=CANVAS_BG, outline="")
                continue
            settled = state != goal and goal[index] == tile
            fill = TILE_HOME if settled else TILE
            self.canvas.create_rectangle(x0, y0, x0 + CELL, y0 + CELL,
                                         fill=fill, outline=TILE_BORDER)
            self.canvas.create_text(x0 + CELL / 2, y0 + CELL / 2, text=str(tile),
                                    fill=INK, font=(FONT, 26, "bold"))

    def scramble(self):
        self.start = random_solvable_state(24, None, GOALS[self.goal_name])
        self._reset_run()
        self.draw(self.start)
        self._set_status("Scrambled with 24 random moves.")

    def reset(self):
        self.start = GOALS[self.goal_name]
        self._reset_run()
        self.draw(self.start)
        self._set_status("Board reset to the goal state.")

    def _reset_run(self):
        self.playing = False
        self.play_button.configure(text="Play")
        self.results = {}
        self.current_result = None
        self.index = 0
        for key in self.table_cells:
            for cell in self.table_cells[key]:
                cell.configure(text="-")
        self._refresh_current_run()

    def solve(self):
        if self.busy:
            return
        if not is_solvable(self.start, GOALS[self.goal_name]):
            self._set_status("This puzzle cannot be solved to the chosen goal.")
            return
        self._reset_run()
        self.busy = True
        self.solve_button.configure(state="disabled")
        self.scramble_button.configure(state="disabled")
        self._set_status("Searching with BFS and A* ...")
        goal = GOALS[self.goal_name]
        worker = threading.Thread(target=self._work, args=(self.start, goal),
                                  daemon=True)
        worker.start()
        self.root.after(60, self._poll)

    def _work(self, start, goal):
        for key in ("bfs", "astar"):
            try:
                result = ALGORITHMS[key](start, goal)
            except Exception as error:
                self.messages.put(("error", key, str(error)))
                continue
            self.messages.put(("result", key, result))
        self.messages.put(("done", None, None))

    def _poll(self):
        finished = False
        try:
            while True:
                kind, key, payload = self.messages.get_nowait()
                if kind == "result":
                    self._accept_result(key, payload)
                elif kind == "error":
                    self._set_status("%s failed: %s" % (key, payload))
                elif kind == "done":
                    finished = True
        except queue.Empty:
            pass
        if finished:
            self.busy = False
            self.solve_button.configure(state="normal")
            self.scramble_button.configure(state="normal")
            if self.current_result and self.current_result.found:
                self._set_status("Solved in %d moves. %s" % (
                    self.current_result.path_length,
                    "Use Play or the step buttons to walk through it."))
            else:
                self._set_status("No solution found.")
            if self.demo_mode and self.current_result:
                self._set_step(len(self.current_result.solution) // 2)
        else:
            self.root.after(60, self._poll)

    def _accept_result(self, key, result):
        self.results[key] = result
        cells = self.table_cells[key]
        if result.found:
            cells[0].configure(text=str(result.path_length))
            cells[1].configure(text=str(result.nodes_expanded))
            cells[2].configure(text="%.4f s" % result.elapsed_seconds)
        else:
            cells[0].configure(text="none")
            cells[1].configure(text=str(result.nodes_expanded))
            cells[2].configure(text="%.4f s" % result.elapsed_seconds)
        if key == self.algorithm_key:
            self.current_result = result
            self.index = 0
            self._refresh_current_run()
            self._set_step(0)

    def _refresh_current_run(self):
        result = self.current_result
        if result is None:
            self.run_title.configure(text="No run yet")
            for value in self.stat_values.values():
                value.configure(text="-")
            self.step_label.configure(text="Step 0 of 0")
            return
        self.run_title.configure(text=result.algorithm)
        self.stat_values["moves"].configure(
            text=str(result.path_length) if result.found else "-")
        self.stat_values["expanded"].configure(text=str(result.nodes_expanded))
        self.stat_values["time"].configure(text="%.3f s" % result.elapsed_seconds)
        self.step_label.configure(
            text="Step 0 of %d" % len(result.solution))

    def _set_step(self, index):
        result = self.current_result
        if result is None or not result.found:
            return
        index = max(0, min(index, len(result.solution)))
        self.index = index
        state = self.start if index == 0 else result.solution[index - 1][1]
        self.draw(state)
        if index == 0:
            self.step_label.configure(text="Step 0 of %d (start)" % len(result.solution))
        else:
            move = result.solution[index - 1][0]
            self.step_label.configure(text="Step %d of %d: blank moves %s" % (
                index, len(result.solution), move.upper()))

    def _prev_step(self):
        self.playing = False
        self.play_button.configure(text="Play")
        self._set_step(self.index - 1)

    def _next_step(self):
        self.playing = False
        self.play_button.configure(text="Play")
        self._set_step(self.index + 1)

    def _toggle_play(self):
        if self.current_result is None:
            return
        if self.playing:
            self.playing = False
            self.play_button.configure(text="Play")
            return
        if self.index >= len(self.current_result.solution):
            self._set_step(0)
        self.playing = True
        self.play_button.configure(text="Pause")
        self.root.after(self._delay(), self._tick)

    def _delay(self):
        return int(1700 - self.speed.get() * 150)

    def _tick(self):
        if not self.playing or self.current_result is None:
            return
        if self.index >= len(self.current_result.solution):
            self.playing = False
            self.play_button.configure(text="Play")
            return
        self._set_step(self.index + 1)
        self.root.after(self._delay(), self._tick)

    def _set_status(self, text):
        self.status.configure(text=text)

    def start_demo(self):
        self.demo_mode = True
        self.start = DEMO_START
        self.draw(self.start)
        self._set_status("Demo: scrambled board, running both algorithms.")
        self.root.after(200, self.solve)

def main(argv=None):
    parser = argparse.ArgumentParser(description="8-puzzle graphical interface")
    parser.add_argument("--demo", action="store_true",
                        help="start from a fixed scrambled board and solve it immediately")
    args = parser.parse_args(argv)

    root = tk.Tk()
    app = PuzzleApp(root)
    if args.demo:
        app.start_demo()
    root.mainloop()

if __name__ == "__main__":
    main()
