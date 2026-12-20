GOAL_BLANK_END = (1, 2, 3, 4, 5, 6, 7, 8, 0)
GOAL_BLANK_MIDDLE = (1, 2, 3, 4, 0, 5, 6, 7, 8)

GOALS = {"end": GOAL_BLANK_END, "middle": GOAL_BLANK_MIDDLE}
GOAL_LABELS = {
    "end": "Blank at the end (bottom-right)",
    "middle": "Blank in the middle",
}
DEFAULT_GOAL_NAME = "end"
GOAL_STATE = GOAL_BLANK_END

SIZE = 3
NUM_CELLS = 9

MOVES = (
    ("Up",    -1,  0),
    ("Down",   1,  0),
    ("Left",   0, -1),
    ("Right",  0,  1),
)

def goal_by_name(name):
    try:
        return GOALS[name]
    except KeyError:
        raise ValueError("unknown goal %r (choose from %s)"
                         % (name, ", ".join(sorted(GOALS))))

def parse_state(text):
    cleaned = text.replace(",", " ").replace("_", " ").strip()
    if len(cleaned.split()) == 1 and len(cleaned) == 9:
        parts = list(cleaned)
    else:
        parts = cleaned.split()
    if len(parts) != NUM_CELLS:
        raise ValueError("a state needs exactly 9 numbers, got %d" % len(parts))
    try:
        numbers = [int(p) for p in parts]
    except ValueError:
        raise ValueError("every cell must be an integer (0-8)")
    if sorted(numbers) != list(range(NUM_CELLS)):
        raise ValueError("the 9 cells must be the numbers 0-8, each used once")
    return tuple(numbers)

def state_to_text(state):
    return " ".join(str(n) for n in state)

def board_string(state):
    lines = ["+---+---+---+"]
    for row in range(SIZE):
        cells = []
        for col in range(SIZE):
            value = state[row * SIZE + col]
            cells.append("|   " if value == 0 else "| %d " % value)
        lines.append("".join(cells) + "|")
        lines.append("+---+---+---+")
    return "\n".join(lines)

def neighbours(state):
    blank = state.index(0)
    row, col = divmod(blank, SIZE)
    result = []
    for name, d_row, d_col in MOVES:
        new_row, new_col = row + d_row, col + d_col
        if 0 <= new_row < SIZE and 0 <= new_col < SIZE:
            target = new_row * SIZE + new_col
            cells = list(state)
            cells[blank], cells[target] = cells[target], cells[blank]
            result.append((name, tuple(cells)))
    return result

def inversion_count(state, goal=None):
    if goal is None:
        tiles = [tile for tile in state if tile != 0]
    else:
        position = {tile: index for index, tile in enumerate(goal)}
        tiles = [position[tile] for tile in state if tile != 0]
    count = 0
    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if tiles[i] > tiles[j]:
                count += 1
    return count

def is_solvable(state, goal=None):
    if goal is None:
        goal = GOAL_STATE
    return inversion_count(state, goal) % 2 == 0

def manhattan_distance(state, goal=GOAL_STATE):
    total = 0
    for index, tile in enumerate(state):
        if tile == 0:
            continue
        current_row, current_col = divmod(index, SIZE)
        goal_row, goal_col = divmod(goal.index(tile), SIZE)
        total += abs(current_row - goal_row) + abs(current_col - goal_col)
    return total

def misplaced_tiles(state, goal=GOAL_STATE):
    return sum(1 for i, tile in enumerate(state) if tile != 0 and tile != goal[i])

def random_solvable_state(steps=25, rng=None, goal=GOAL_STATE):
    import random
    rng = rng or random.Random()
    state = goal
    previous = None
    for _ in range(steps):
        options = [(name, nxt) for name, nxt in neighbours(state) if nxt != previous]
        previous = state
        _, state = rng.choice(options)
    return state
