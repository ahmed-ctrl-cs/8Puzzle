import random

GOAL_STATE = (1, 2, 3, 4, 5, 6, 7, 8, 0)

MOVES = [
    ("Up", -1, 0),
    ("Down", 1, 0),
    ("Left", 0, -1),
    ("Right", 0, 1),
]


def parse_board(text):
    parts = text.replace(",", " ").split()
    if len(parts) != 9:
        raise ValueError("Please enter exactly 9 numbers from 0 to 8.")

    numbers = []
    for part in parts:
        try:
            numbers.append(int(part))
        except ValueError:
            raise ValueError("Every square must be a whole number from 0 to 8.")

    if sorted(numbers) != list(range(9)):
        raise ValueError("Use each number from 0 to 8 exactly once.")

    return tuple(numbers)


def format_board(state):
    lines = ["+---+---+---+"]
    for row in range(3):
        row_text = "|"
        for col in range(3):
            tile = state[row * 3 + col]
            if tile == 0:
                row_text += "   |"
            else:
                row_text += f" {tile} |"
        lines.append(row_text)
        lines.append("+---+---+---+")
    return "\n".join(lines)


def get_neighbors(state):
    blank_index = state.index(0)
    blank_row = blank_index // 3
    blank_col = blank_index % 3

    neighbors = []
    for move_name, row_change, col_change in MOVES:
        new_row = blank_row + row_change
        new_col = blank_col + col_change
        if 0 <= new_row < 3 and 0 <= new_col < 3:
            target_index = new_row * 3 + new_col
            board = list(state)
            board[blank_index], board[target_index] = board[target_index], board[blank_index]
            neighbors.append((move_name, tuple(board)))

    return neighbors


def count_inversions(state):
    tiles = [tile for tile in state if tile != 0]
    inversions = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                inversions += 1
    return inversions


def is_solvable(state):
    return count_inversions(state) % 2 == 0


def manhattan_distance(state):
    total = 0
    for index, tile in enumerate(state):
        if tile == 0:
            continue
        current_row = index // 3
        current_col = index % 3
        goal_index = GOAL_STATE.index(tile)
        goal_row = goal_index // 3
        goal_col = goal_index % 3
        total += abs(current_row - goal_row) + abs(current_col - goal_col)
    return total


def make_random_puzzle(steps=25):
    state = GOAL_STATE
    previous_state = None
    for _ in range(steps):
        choices = []
        for _, next_state in get_neighbors(state):
            if next_state != previous_state:
                choices.append(next_state)
        previous_state = state
        state = random.choice(choices)
    return state
