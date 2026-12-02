"""
Steps:
  1. Put the mouse's cell in a waiting line (queue).
  2. Take the next cell. If it is the cheese, stop.
  3. Otherwise add each open, unvisited up/down/left/right neighbor to the
     line, mark it visited, and remember its parent.
  4. If the line runs out, the cheese cannot be reached.
  5. If found, follow the parent map back to the mouse and flip it.
"""
import random
from collections import deque

OPEN = 0
MOUSE = 1
CHEESE = 2
WALL = 3   # AGREE THIS NUMBER WITH THE PERSON WRITING edit_maze.py

# row/column change for up, down, left, right (no diagonals)
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def _inside(grid, row, col):
    return 0 <= row < len(grid) and 0 <= col < len(grid[0])


def find_cell(grid, value):
    """Return (row, col) of the first cell equal to value, or None."""
    for r, line in enumerate(grid):
        for c, cell in enumerate(line):
            if cell == value:
                return (r, c)
    return None


def get_neighbors(grid, cell):
    """Return the up/down/left/right neighbors that are inside the grid and not walls."""
    row, col = cell
    neighbors = []
    for d_row, d_col in DIRECTIONS:
        n_row, n_col = row + d_row, col + d_col
        if _inside(grid, n_row, n_col) and grid[n_row][n_col] != WALL:
            neighbors.append((n_row, n_col))
    return neighbors


def find_shortest_path(grid, start, goal):
    """Run BFS and stop as soon as the goal is discovered.

    Returns:
        visited_order: cells discovered by BFS, in discovery order
        parent: maps each discovered cell to the cell before it
        found: True if the goal was reached, otherwise False
    """
    if not grid or start is None or goal is None:
        return [], {}, False

    for row, col in (start, goal):
        if not _inside(grid, row, col) or grid[row][col] == WALL:
            return [], {}, False

    # This also handles the case where start and goal are the same cell.
    if start == goal:
        return [start], {start: None}, True

    queue = deque([start])
    visited = {start}
    parent = {start: None}
    visited_order = [start]

    while queue:
        cell = queue.popleft()

        for neighbor in get_neighbors(grid, cell):
            if neighbor in visited:
                continue

            # Mark the cell when it is first discovered so it is not queued twice.
            visited.add(neighbor)
            parent[neighbor] = cell
            visited_order.append(neighbor)

            # BFS reaches cells in order of distance. Finding the goal here
            # means this is already the shortest path, so stop immediately.
            if neighbor == goal:
                return visited_order, parent, True

            queue.append(neighbor)

    # The queue became empty, so no path to the goal exists.
    return visited_order, parent, False


def reconstruct_path(parent, goal):
    """Follow parents from the goal back to the start, then flip. [] if not reached."""
    if goal not in parent:
        return []
    path = []
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = parent[cell]
    path.reverse()
    return path


def is_cheese_reachable(found):
    """Reports the 'found' result from find_shortest_path."""
    return bool(found)


def solve(grid):
    """Find the mouse and cheese in the grid and run the whole search.
    """
    start = find_cell(grid, MOUSE)
    goal = find_cell(grid, CHEESE)
    visited_order, parent, found = find_shortest_path(grid, start, goal)
    if is_cheese_reachable(found):
        path = reconstruct_path(parent, goal)
        return len(path) - 1, path, visited_order
    return None, [], visited_order

def explore(grid):
    """Return (moves, found).

    moves = every cell the mouse stood on, in order (backtracking steps included)
    found = True if the mouse reached the cheese
    """
    start = find_cell(grid, MOUSE)
    if start is None:
        return [], False

    visited = {start}
    way_back = [start]      # the cells from the start to where the mouse is now
    moves = [start]

    while way_back:
        row, col = way_back[-1]

        if grid[row][col] == CHEESE:      # the mouse found the cheese
            return moves, True

        # cells next to the mouse that it has not visited yet
        choices = []
        for neighbor in get_neighbors(grid, (row, col)):
            if neighbor not in visited:
                choices.append(neighbor)

        if choices:
            cheese_next = [c for c in choices if grid[c[0]][c[1]] == CHEESE]
            next_cell = cheese_next[0] if cheese_next else random.choice(choices)
            visited.add(next_cell)
            way_back.append(next_cell)
            moves.append(next_cell)
        else:
            way_back.pop()                       # dead end, step back
            if way_back:
                moves.append(way_back[-1])

    return moves, False