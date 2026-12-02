import random
import maze_model
GRID_SIZE = maze_model.create_grid()
size = len(GRID_SIZE)

EMPTY = 0
MOUSE = 1
CHEESE = 2
OBSTACLE = 3

def add_obstacle(obstacles, cell, mouse, cheese):
    row, col = cell

    if not (0 <= row < len(GRID_SIZE) and 0 <= col < len(GRID_SIZE[0])):
        return False

    if cell == mouse or cell == cheese:
        return False

    obstacles.add(cell)
    return True


def remove_obstacle(obstacles, cell):
    if cell in obstacles:
        obstacles.remove(cell)
        return True
    return False

def randomize_maze(obstacles, mouse, cheese):
    for row in range(len(GRID_SIZE)):
        for col in range(len(GRID_SIZE[0])):
            if random.random() < 0.3:
                add_obstacle(obstacles, (row, col), mouse, cheese)
    return True

def connected_maze(obstacles, mouse, cheese):
    size = len(GRID_SIZE)
    cells = size // 2
    directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]


    walls = set()
    for row in range(size):
        for col in range(size):
            walls.add((row, col))

    start = (0, 0)
    visited = {start}
    stack = [start]
    walls.discard((2 * start[0] + 1, 2 * start[1] + 1))

    while stack:
        r, c = stack[-1]

        options = []
        for d_row, d_col in directions:
            n_row, n_col = r + d_row, c + d_col
            if 0 <= n_row < cells and 0 <= n_col < cells and (n_row, n_col) not in visited:
                options.append((n_row, n_col))

        if options:
            n_row, n_col = random.choice(options)
            walls.discard((r + n_row + 1, c + n_col + 1))
            walls.discard((2 * n_row + 1, 2 * n_col + 1))
            visited.add((n_row, n_col))
            stack.append((n_row, n_col))
        else:
            stack.pop()

    for spot in (mouse, cheese):
        walls.discard(spot)
        row, col = spot
        neighbors = []
        for d_row, d_col in directions:
            if 0 <= row + d_row < size and 0 <= col + d_col < size:
                neighbors.append((row + d_row, col + d_col))
        if all(cell in walls for cell in neighbors):
            walls.discard(neighbors[0])

    for cell in walls:
        add_obstacle(obstacles, cell, mouse, cheese)
    return True


def clear_maze(obstacles):
    obstacles.clear()
    return True


def regenerate_maze(obstacles, mouse, cheese):
    clear_maze(obstacles)
    randomize_maze(obstacles, mouse, cheese)
    return True

def regenerate_connected_maze(obstacles, mouse, cheese):
    clear_maze(obstacles)
    connected_maze(obstacles, mouse, cheese)
    return True
