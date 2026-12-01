import heapq

OPEN = 0
MOUSE = 1
CHEESE = 2
WALL = 3

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def find_cell(grid, value):
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] == value:
                return (row, col)
    return None


def get_neighbors(grid, cell):
    row, col = cell
    neighbors = []

    for dr, dc in DIRECTIONS:
        new_row = row + dr
        new_col = col + dc

        if (0 <= new_row < len(grid)
                and 0 <= new_col < len(grid[0])
                and grid[new_row][new_col] != WALL):
            neighbors.append((new_row, new_col))

    return neighbors


def find_shortest_path(grid, start, goal):
    if start is None or goal is None:
        return [], {}, False

    if (not 0 <= start[0] < len(grid)
            or not 0 <= start[1] < len(grid[0])):
        return [], {}, False

    if (not 0 <= goal[0] < len(grid)
            or not 0 <= goal[1] < len(grid[0])):
        return [], {}, False

    if grid[start[0]][start[1]] == WALL:
        return [], {}, False

    if grid[goal[0]][goal[1]] == WALL:
        return [], {}, False

    queue = [(0, start)]
    distances = {start: 0}
    parent = {start: None}
    visited = set()
    visited_order = []

    while queue:
        distance, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)
        visited_order.append(current)

        if current == goal:
            return visited_order, parent, True

        for neighbor in get_neighbors(grid, current):
            if neighbor in visited:
                continue

            new_distance = distance + 1

            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_distance
                parent[neighbor] = current
                heapq.heappush(queue, (new_distance, neighbor))

    return visited_order, parent, False


def reconstruct_path(parent, goal):
    if goal not in parent:
        return []

    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parent[current]

    path.reverse()
    return path


def solve(grid):
    start = find_cell(grid, MOUSE)
    goal = find_cell(grid, CHEESE)

    visited_order, parent, found = find_shortest_path(
        grid, start, goal
    )

    if found:
        path = reconstruct_path(parent, goal)
        return len(path) - 1, path, visited_order

    return None, [], visited_order
