"""Glue between the web page and your Python files.
Replaces the tkinter/pygame parts of gui.py: it keeps the maze state
and calls maze_model, edit_maze, bfs and dijkstra exactly as gui.py did."""
import json
import maze_model
import edit_maze
import bfs
import dijkstra

mouse = (0, 0)
cheese = (15, 15)
obstacles = set()


def build_grid():
    grid = maze_model.create_grid()
    for (row, col) in obstacles:
        grid[row][col] = bfs.WALL
    grid = maze_model.place_mouse(grid, mouse)
    grid = maze_model.place_cheese(grid, cheese)
    return grid


def state():
    return json.dumps({"mouse": mouse, "cheese": cheese, "obstacles": sorted(obstacles)})


def place_mouse(row, col):
    global mouse
    cell = (row, col)
    if cell != cheese and cell not in obstacles:
        mouse = cell
        return True
    return False


def place_cheese(row, col):
    global cheese
    cell = (row, col)
    if cell != mouse and cell not in obstacles:
        cheese = cell
        return True
    return False


def add_obstacle(row, col):
    return edit_maze.add_obstacle(obstacles, (row, col), mouse, cheese)


def remove_obstacle(row, col):
    return edit_maze.remove_obstacle(obstacles, (row, col))


def randomize():
    edit_maze.regenerate_maze(obstacles, mouse, cheese)


def clear():
    edit_maze.clear_maze(obstacles)


def reachable():
    steps, _, _ = bfs.solve(build_grid())
    return steps is not None


def solve(method):
    solver = dijkstra if method == "dijkstra" else bfs
    steps, path, visited = solver.solve(build_grid())
    return json.dumps({"steps": steps, "path": path, "visited": visited})


def blind():
    moves, found = bfs.explore(build_grid())
    return json.dumps({"moves": moves, "found": found})
