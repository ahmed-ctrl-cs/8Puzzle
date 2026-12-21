import heapq
import time
from collections import deque

from puzzle import GOAL_STATE, get_neighbors, manhattan_distance


def build_path(parents, goal_state):
    steps = []
    state = goal_state
    while parents[state] is not None:
        previous_state, move_name = parents[state]
        steps.append((move_name, state))
        state = previous_state
    steps.reverse()
    return steps


def bfs(start):
    start_time = time.perf_counter()

    queue = deque([start])
    parents = {start: None}
    nodes_expanded = 0
    max_frontier = 1

    while queue:
        if len(queue) > max_frontier:
            max_frontier = len(queue)

        current = queue.popleft()
        nodes_expanded += 1

        if current == GOAL_STATE:
            return {
                "algorithm": "BFS",
                "steps": build_path(parents, current),
                "nodes_expanded": nodes_expanded,
                "max_frontier": max_frontier,
                "time_seconds": time.perf_counter() - start_time,
            }

        for move_name, next_state in get_neighbors(current):
            if next_state not in parents:
                parents[next_state] = (current, move_name)
                queue.append(next_state)

    return None


def astar(start):
    start_time = time.perf_counter()

    start_estimate = manhattan_distance(start)
    frontier = [(start_estimate, 0, start)]
    cost_so_far = {start: 0}
    parents = {start: None}
    nodes_expanded = 0
    max_frontier = 1

    while frontier:
        if len(frontier) > max_frontier:
            max_frontier = len(frontier)

        _, moves_so_far, current = heapq.heappop(frontier)

        if moves_so_far > cost_so_far[current]:
            continue

        nodes_expanded += 1

        if current == GOAL_STATE:
            return {
                "algorithm": "A* (Manhattan)",
                "steps": build_path(parents, current),
                "nodes_expanded": nodes_expanded,
                "max_frontier": max_frontier,
                "time_seconds": time.perf_counter() - start_time,
            }

        for move_name, next_state in get_neighbors(current):
            new_cost = moves_so_far + 1
            if next_state not in cost_so_far or new_cost < cost_so_far[next_state]:
                cost_so_far[next_state] = new_cost
                parents[next_state] = (current, move_name)
                estimated_total = new_cost + manhattan_distance(next_state)
                heapq.heappush(frontier, (estimated_total, new_cost, next_state))

    return None
