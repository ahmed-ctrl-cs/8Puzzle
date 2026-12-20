import heapq
import itertools
import time
from collections import deque
from dataclasses import dataclass
from functools import partial

from puzzle import GOAL_STATE, manhattan_distance, misplaced_tiles, neighbours

@dataclass
class SearchResult:
    algorithm: str
    found: bool
    solution: list
    nodes_expanded: int
    nodes_generated: int
    max_frontier: int
    elapsed_seconds: float
    cost: int

    @property
    def path_length(self):
        return len(self.solution)

def _reconstruct(parents, state):
    steps = []
    while parents[state][0] is not None:
        previous, move = parents[state]
        steps.append((move, state))
        state = previous
    steps.reverse()
    return steps

def _empty(label, start_time, expanded, generated, frontier):
    return SearchResult(label, False, [], expanded, generated, frontier,
                        time.perf_counter() - start_time, -1)

def bfs(start, goal=GOAL_STATE, max_nodes=3_000_000):
    started = time.perf_counter()
    if start == goal:
        return SearchResult("BFS", True, [], 0, 1, 1,
                            time.perf_counter() - started, 0)

    frontier = deque([start])
    parents = {start: (None, None)}
    expanded = 0
    generated = 1
    max_frontier = 1

    while frontier:
        if expanded > max_nodes:
            return _empty("BFS", started, expanded, generated, max_frontier)
        max_frontier = max(max_frontier, len(frontier))
        state = frontier.popleft()
        expanded += 1

        for move, nxt in neighbours(state):
            if nxt in parents:
                continue
            parents[nxt] = (state, move)
            generated += 1
            if nxt == goal:
                solution = _reconstruct(parents, nxt)
                return SearchResult("BFS", True, solution, expanded, generated,
                                    max(max_frontier, len(frontier) + 1),
                                    time.perf_counter() - started, len(solution))
            frontier.append(nxt)

    return _empty("BFS", started, expanded, generated, max_frontier)

def astar(start, goal=GOAL_STATE, heuristic=manhattan_distance,
          label="A* (Manhattan)"):
    started = time.perf_counter()
    tie_breaker = itertools.count()

    frontier = [(heuristic(start, goal), 0, next(tie_breaker), start)]
    best_g = {start: 0}
    parents = {start: (None, None)}
    expanded = 0
    generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        _, g, _, state = heapq.heappop(frontier)

        if g > best_g.get(state, float("inf")):
            continue

        expanded += 1
        if state == goal:
            solution = _reconstruct(parents, state)
            return SearchResult(label, True, solution, expanded, generated,
                                max_frontier, time.perf_counter() - started,
                                len(solution))

        for move, nxt in neighbours(state):
            new_g = g + 1
            if new_g < best_g.get(nxt, float("inf")):
                best_g[nxt] = new_g
                parents[nxt] = (state, move)
                generated += 1
                heapq.heappush(frontier,
                               (new_g + heuristic(nxt, goal), new_g,
                                next(tie_breaker), nxt))

    return _empty(label, started, expanded, generated, max_frontier)

def greedy_best_first(start, goal=GOAL_STATE, heuristic=manhattan_distance,
                      label="Greedy (Manhattan)"):
    started = time.perf_counter()
    tie_breaker = itertools.count()
    frontier = [(heuristic(start, goal), next(tie_breaker), start)]
    parents = {start: (None, None)}
    expanded = 0
    generated = 1
    max_frontier = 1

    while frontier:
        max_frontier = max(max_frontier, len(frontier))
        _, _, state = heapq.heappop(frontier)
        expanded += 1
        if state == goal:
            solution = _reconstruct(parents, state)
            return SearchResult(label, True, solution, expanded, generated,
                                max_frontier, time.perf_counter() - started,
                                len(solution))
        for move, nxt in neighbours(state):
            if nxt in parents:
                continue
            parents[nxt] = (state, move)
            generated += 1
            heapq.heappush(frontier, (heuristic(nxt, goal), next(tie_breaker), nxt))

    return _empty(label, started, expanded, generated, max_frontier)

def _depth_limited(start, limit, goal):
    expanded = 0
    steps = []
    on_path = {start}

    def dfs(state, depth):
        nonlocal expanded
        expanded += 1
        if state == goal:
            return True
        if depth == limit:
            return False
        for move, nxt in neighbours(state):
            if nxt in on_path:
                continue
            on_path.add(nxt)
            steps.append((move, nxt))
            if dfs(nxt, depth + 1):
                return True
            steps.pop()
            on_path.discard(nxt)
        return False

    found = dfs(start, 0)
    return found, list(steps), expanded

def iddfs(start, goal=GOAL_STATE, max_depth=30, label="IDDFS"):
    started = time.perf_counter()
    total_expanded = 0
    for limit in range(max_depth + 1):
        found, steps, expanded = _depth_limited(start, limit, goal)
        total_expanded += expanded
        if found:
            return SearchResult(label, True, steps, total_expanded, total_expanded,
                                limit + 1, time.perf_counter() - started, len(steps))
    return _empty(label, started, total_expanded, total_expanded, 0)

ALGORITHMS = {
    "bfs": bfs,
    "astar": partial(astar, heuristic=manhattan_distance, label="A* (Manhattan)"),
    "astar-misplaced": partial(astar, heuristic=misplaced_tiles,
                               label="A* (Misplaced tiles)"),
    "greedy": partial(greedy_best_first, heuristic=manhattan_distance,
                      label="Greedy (Manhattan)"),
    "iddfs": partial(iddfs, max_depth=30, label="IDDFS (limit 30)"),
}

ALGORITHM_LABELS = {
    "bfs": "BFS",
    "astar": "A* (Manhattan)",
    "astar-misplaced": "A* (misplaced tiles)",
    "greedy": "Greedy best-first",
    "iddfs": "IDDFS",
}

DEFAULT_ALGORITHMS = ("bfs", "astar")
