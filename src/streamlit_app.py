import os
import time

import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from streamlit_image_coordinates import streamlit_image_coordinates

import maze_model
import edit_maze
import bfs
import dijkstra

st.set_page_config(page_title="Shortest Pathfinder Maze", page_icon="🧀", layout="wide")

GRID_SIZE = len(maze_model.create_grid())
CELL = 35
BOARD = GRID_SIZE * CELL
ICON = CELL - 4

PANEL = (255, 248, 230)
GREEN = (163, 181, 116)
YELLOW = (255, 255, 0)
BLUE = (0, 165, 255)
BLACK = (0, 0, 0)

MODES = {
    "mouse": "Place mouse",
    "cheese": "Place cheese",
    "obstacle": "Place obstacle",
    "remove": "Remove obstacle",
}


def new_anim():
    return {"visited": [], "path": [], "step": 0,
            "running": False, "paused": False, "blind": False}


def new_result():
    return {"kind": None, "found": False, "moves": None,
            "explored": 0, "shortest": None, "message": ""}


def init_state():
    ss = st.session_state
    if "mouse" not in ss:
        ss.mouse = (0, 0)
        ss.cheese = (GRID_SIZE - 1, GRID_SIZE - 1)
        ss.obstacles = set()
        ss.mode = "mouse"
        ss.anim = new_anim()
        ss.result = new_result()
        ss.last_click = None


def build_grid():
    ss = st.session_state
    grid = maze_model.create_grid()
    for (row, col) in ss.obstacles:
        grid[row][col] = bfs.WALL
    grid = maze_model.place_mouse(grid, ss.mouse)
    grid = maze_model.place_cheese(grid, ss.cheese)
    return grid


def reset_animation():
    ss = st.session_state
    ss.anim = new_anim()
    ss.result = new_result()


def check_reachable():
    ss = st.session_state
    steps, _, _ = bfs.solve(build_grid())
    if steps is None:
        warning = "No valid path.\nThe cheese cannot be reached."
        if ss.result["message"]:
            ss.result["message"] += "\n\n" + warning
        else:
            ss.result["message"] = warning


def run_animation(solver):
    reset_animation()
    ss = st.session_state
    steps, path, visited_order = solver.solve(build_grid())

    ss.anim.update(visited=visited_order, path=path, step=0, running=True)
    ss.result.update(kind="BFS" if solver is bfs else "Dijkstra",
                     found=steps is not None, moves=steps,
                     explored=len(visited_order))


def run_blind_animation():
    reset_animation()
    ss = st.session_state
    grid = build_grid()
    moves, found = bfs.explore(grid)
    shortest, _, _ = bfs.solve(grid)

    ss.anim.update(visited=moves, path=[], step=0, running=True, blind=True)
    ss.result.update(kind="Blind exploration", found=found,
                     moves=max(len(moves) - 1, 0),
                     explored=len(set(moves)), shortest=shortest)


def pause_animation():
    anim = st.session_state.anim
    if anim["running"]:
        anim["paused"] = not anim["paused"]


def randomize():
    ss = st.session_state
    reset_animation()
    edit_maze.regenerate_maze(ss.obstacles, ss.mouse, ss.cheese)
    check_reachable()


def clear():
    ss = st.session_state
    reset_animation()
    edit_maze.clear_maze(ss.obstacles)


def on_cell_click(cell):
    ss = st.session_state
    reset_animation()
    mode = ss.mode

    if mode == "mouse":
        if cell != ss.cheese and cell not in ss.obstacles:
            ss.mouse = cell
        else:
            ss.result["message"] = "Can't place the mouse on the\ncheese or on an obstacle."
    elif mode == "cheese":
        if cell != ss.mouse and cell not in ss.obstacles:
            ss.cheese = cell
        else:
            ss.result["message"] = "Can't place the cheese on the\nmouse or on an obstacle."
    elif mode == "obstacle":
        if not edit_maze.add_obstacle(ss.obstacles, cell, ss.mouse, ss.cheese):
            ss.result["message"] = "Can't place an obstacle on the\nmouse or on the cheese."
    elif mode == "remove":
        edit_maze.remove_obstacle(ss.obstacles, cell)

    check_reachable()


@st.cache_resource
def load_icon(filename):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    try:
        image = Image.open(path).convert("RGBA")
    except (FileNotFoundError, OSError):
        return None
    box = image.getbbox()
    if box:
        image = image.crop(box)
    scale = ICON / max(image.size)
    new_size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
    return image.resize(new_size, Image.LANCZOS)


@st.cache_resource
def get_font():
    try:
        return ImageFont.load_default(size=20)
    except TypeError:
        return ImageFont.load_default()


def draw_piece(img, draw, icon, letter, cell):
    row, col = cell
    if icon is not None:
        x = col * CELL + (CELL - icon.width) // 2
        y = row * CELL + (CELL - icon.height) // 2
        img.paste(icon, (x, y), icon)
    else:
        draw.text((col * CELL + 11, row * CELL + 7), letter, fill=BLACK, font=get_font())


def render_board():
    ss = st.session_state
    anim = ss.anim

    img = Image.new("RGB", (BOARD, BOARD), PANEL)
    draw = ImageDraw.Draw(img)

    def fill(cell, color):
        r, c = cell
        draw.rectangle([c * CELL, r * CELL, (c + 1) * CELL - 1, (r + 1) * CELL - 1], fill=color)

    step = anim["step"]
    visited_count = min(step, len(anim["visited"]))
    path_count = max(0, step - len(anim["visited"]))

    for cell in anim["visited"][:visited_count]:
        fill(cell, YELLOW)
    for cell in anim["path"][:path_count]:
        fill(cell, BLUE)
    for cell in ss.obstacles:
        fill(cell, GREEN)

    for i in range(GRID_SIZE + 1):
        draw.line([(i * CELL, 0), (i * CELL, BOARD)], fill=GREEN, width=1)
        draw.line([(0, i * CELL), (BOARD, i * CELL)], fill=GREEN, width=1)
    draw.rectangle([0, 0, BOARD - 1, BOARD - 1], outline=GREEN, width=4)

    mouse_spot = ss.mouse
    if anim["blind"] and step > 0:
        mouse_spot = anim["visited"][visited_count - 1]
    elif path_count > 0:
        mouse_spot = anim["path"][path_count - 1]

    if mouse_spot != ss.cheese:
        draw_piece(img, draw, load_icon("cheese.png"), "C", ss.cheese)
    draw_piece(img, draw, load_icon("mouse.png"), "M", mouse_spot)
    return img


def moves_text(count):
    return str(count) + (" move" if count == 1 else " moves")


def result_text():
    ss = st.session_state
    result, anim = ss.result, ss.anim

    if result["kind"] is None:
        return result["message"] or "Place the mouse, cheese and\nobstacles, then choose a solver."

    lines = ["Method: " + result["kind"]]

    if anim["running"]:
        lines.append("Status: Paused" if anim["paused"] else "Status: Running...")
        if not result["found"]:
            lines.append("")
            if result["kind"] == "Blind exploration":
                lines.append("Result: Cheese not found")
            else:
                lines.append("Result: No valid path")
            lines.append("The cheese cannot be reached.")

    elif result["kind"] == "Blind exploration":
        if result["found"]:
            lines.append("Result: Cheese found")
            lines.append("Moves made: " + moves_text(result["moves"]))
            lines.append("(this includes steps back)")
        else:
            lines.append("Result: Cheese not found")
            lines.append("The cheese cannot be reached.")
            lines.append("Moves made: " + moves_text(result["moves"]))
        lines.append("Cells visited: " + str(result["explored"]))

    else:
        if result["found"]:
            lines.append("Result: Cheese is reachable")
            lines.append("Shortest route: " + moves_text(result["moves"]))
        else:
            lines.append("Result: No valid path")
            lines.append("The cheese cannot be reached.")
        lines.append("Cells explored: " + str(result["explored"]))

    return "\n".join(lines)


init_state()
ss = st.session_state

st.title("🧀 Shortest Pathfinder Maze")
st.caption("Group 4 · A mouse looks for cheese in a 16 x 16 maze. "
           "BFS and Dijkstra find the fewest moves; the blind mouse explores randomly.")

with st.sidebar:
    st.header("Customize")
    st.radio("Click on the maze to:", list(MODES), format_func=MODES.get, key="mode")

    st.header("Controls")
    st.button("Solve using BFS", on_click=run_animation, args=(bfs,), use_container_width=True)
    st.button("Solve using Dijkstra", on_click=run_animation, args=(dijkstra,), use_container_width=True)
    st.button("Run blind exploration", on_click=run_blind_animation, use_container_width=True)
    st.button("Resume" if ss.anim["paused"] else "Pause", on_click=pause_animation,
              disabled=not ss.anim["running"], use_container_width=True)
    c1, c2 = st.columns(2)
    c1.button("Randomize", on_click=randomize, use_container_width=True)
    c2.button("Clear", on_click=clear, use_container_width=True)
    speed = st.slider("Animation speed (steps per second)", 5, 60, 25)

board_col, result_col = st.columns([3, 2])

with result_col:
    st.subheader("Result")
    st.code(result_text(), language=None)

with board_col:
    board_slot = st.empty()

    if ss.anim["running"] and not ss.anim["paused"]:
        total = len(ss.anim["visited"]) + len(ss.anim["path"])
        board_slot.image(render_board(), width=BOARD)
        while ss.anim["step"] < total:
            time.sleep(1 / speed)
            ss.anim["step"] += 1
            board_slot.image(render_board(), width=BOARD)
        ss.anim["running"] = False
        st.rerun()

    elif ss.anim["running"]:
        board_slot.image(render_board(), width=BOARD)

    else:
        with board_slot.container():
            click = streamlit_image_coordinates(render_board(), key="board")
        if click:
            key = (click["x"], click["y"], click.get("unix_time"))
            if key != ss.last_click:
                ss.last_click = key
                col = int(click["x"] / click["width"] * GRID_SIZE)
                row = int(click["y"] / click["height"] * GRID_SIZE)
                if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
                    on_cell_click((row, col))
                    st.rerun()
