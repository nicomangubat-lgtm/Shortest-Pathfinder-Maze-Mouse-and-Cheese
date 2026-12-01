import random

GRID_SIZE = 16

EMPTY = 0
MOUSE = 1
CHEESE = 2
OBSTACLE = 3


def add_obstacle(obstacles, cell, mouse, cheese):
    row, col = cell

    if not (0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE):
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
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            if random.random() < 0.25:
                add_obstacle(obstacles, (row, col), mouse, cheese)
    return True


def clear_maze(obstacles):
    obstacles.clear()
    return True


def regenerate_maze(obstacles, mouse, cheese):
    clear_maze(obstacles)
    randomize_maze(obstacles, mouse, cheese)
    return True