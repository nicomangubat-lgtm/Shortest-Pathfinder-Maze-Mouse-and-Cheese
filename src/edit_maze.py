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
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    walls = set()
    for row in range(size):
        for col in range(size):
            walls.add((row, col))

    walls.remove((0, 0))
    stack = [(0, 0)]
    while stack:
        row, col = stack[-1]


        choices = []
        for d_row, d_col in directions:
            new_row, new_col = row + 2 * d_row, col + 2 * d_col
            if 0 <= new_row < size and 0 <= new_col < size and (new_row, new_col) in walls:
                choices.append((new_row, new_col))

        if choices:
            new_row, new_col = random.choice(choices)
            walls.remove((new_row, new_col))
            walls.remove(((row + new_row) // 2, (col + new_col) // 2))
            stack.append((new_row, new_col))
        else:
            stack.pop()

    if size % 2 == 0:
        for i in range(size):
            if (size - 2, i) not in walls:
                walls.discard((size - 1, i))
        for i in range(size):
            if (i, size - 2) not in walls:
                walls.discard((i, size - 1))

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
