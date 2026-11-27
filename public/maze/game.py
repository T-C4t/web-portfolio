import random
from collections import deque


def makeField(w, h):
    if w % 2 == 0 or h % 2 == 0:
        raise ValueError("w and h must be odd numbers")
    return [["w"] * w for _ in range(h)]


def renderField(field):
    SYMBOLS = {"w": "█", "p": "@", "e": "E"}
    return "\n".join("".join(SYMBOLS.get(cell, cell) for cell in row) for row in field)


def _move(field, player, direction):
    x, y = player
    match direction:
        case "up" | "w":
            new_x, new_y = x, y - 1
        case "down" | "s":
            new_x, new_y = x, y + 1
        case "left" | "a":
            new_x, new_y = x - 1, y
        case "right" | "d":
            new_x, new_y = x + 1, y
        case _:
            return field, player, "Neplatný směr pohybu."
    if (
        0 <= new_x < len(field[0])
        and 0 <= new_y < len(field)
        and field[new_y][new_x] != "w"
    ):
        field[y][x] = " "
        field[new_y][new_x] = "p"
        return field, (new_x, new_y), ""
    return field, player, "Nelze se pohybovat tímto směrem."


# expose the correct one
move = _move


def randomPossibleNeighbor(field, cell, visited):
    neighbors = [
        (cell[0], cell[1] + 2),
        (cell[0], cell[1] - 2),
        (cell[0] - 2, cell[1]),
        (cell[0] + 2, cell[1]),
    ]
    possibleNeighbors = [
        neighbor
        for neighbor in neighbors
        if 0 < neighbor[0] < len(field[0]) - 1
        and 0 < neighbor[1] < len(field) - 1
        and neighbor not in visited
    ]
    return random.choice(possibleNeighbors) if possibleNeighbors else None


def carveMaze(field, x, y):
    visited = {(x, y)}
    dfsStack = [(x, y)]
    start = (x, y)

    while dfsStack:
        cell = dfsStack[-1]
        nCell = randomPossibleNeighbor(field, cell, visited)
        if nCell is not None:
            wall = ((cell[0] + nCell[0]) // 2, (cell[1] + nCell[1]) // 2)
            field[wall[1]][wall[0]] = " "
            field[nCell[1]][nCell[0]] = " "
            visited.add(nCell)
            dfsStack.append(nCell)
        else:
            dfsStack.pop()
    field[y][x] = "p"

    exit_cell = farthestCell(field, start)
    field[exit_cell[1]][exit_cell[0]] = "e"
    return field, exit_cell


def farthestCell(field, start):
    dist = {start: 0}
    queue = deque([start])
    farthest = start
    while queue:
        cell = queue.popleft()
        x, y = cell
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            neighbor = (x + dx, y + dy)
            nx, ny = neighbor
            if (
                0 <= ny < len(field)
                and 0 <= nx < len(field[0])
                and neighbor not in dist
                and field[ny][nx] != "w"
            ):
                dist[neighbor] = dist[cell] + 1
                if dist[neighbor] > dist[farthest]:
                    farthest = neighbor
                queue.append(neighbor)
    return farthest


def new_game(scale):
    h = 10 * scale + 1
    w = 2 * h + 1
    start = (w // 2, h - 2)
    field, exit_cell = carveMaze(makeField(w, h), w // 2, h - 2)
    return {
        "field": field,
        "player": [start[0], start[1]],
        "exit": [exit_cell[0], exit_cell[1]],
        "scale": scale,
        "message": "",
        "won": False,
    }


def apply_move(state, direction):
    field, player, message = move(state["field"], list(state["player"]), direction)
    won = tuple(player) == tuple(state["exit"])
    if won:
        message = "Gratulujeme! Našli jste východ!"
    return {
        "field": field,
        "player": [player[0], player[1]],
        "exit": state["exit"],
        "scale": state["scale"],
        "message": message,
        "won": won,
    }


_state = None


def start_game(scale):
    global _state
    _state = new_game(scale)
    return {"maze": renderField(_state["field"]), "message": "", "won": False}


def move_game(direction):
    global _state
    if _state is None:
        return {"maze": "", "message": "Nejprve spustte hru.", "won": False}
    if _state["won"]:
        return {
            "maze": renderField(_state["field"]),
            "message": _state["message"],
            "won": True,
        }
    _state = apply_move(_state, direction)
    return {
        "maze": renderField(_state["field"]),
        "message": _state["message"],
        "won": _state["won"],
    }
