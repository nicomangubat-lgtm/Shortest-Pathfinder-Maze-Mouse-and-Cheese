import os
import sys
import random
import traceback
import tkinter as tk
from tkinter import messagebox
import pygame

import maze_model
import edit_maze
import bfs
import dijkstra

GRID_SIZE = len(maze_model.create_grid())
CELL = 35
BOARD = GRID_SIZE * CELL
ICON = CELL - 4
FPS = 30

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 165, 255)


WIN_W, WIN_H = 1100, 620
BTN_W, BTN_H, BTN_GAP, BTN_TOP = 400, 56, 80, 260


GAME_W, GAME_H = 1100, 680
GRASS_H = 60

GREEN, BORDER, TEXT, RED = "#A3B574", "#A9BF7B", "#4F6F14", "#E05252"
PANEL = "#FFF8E6"
SELECTED = "#C9DA9A"

ABOUT_TEXT = (
    "Shortest Pathfinder Maze - By Group 4\n\n"
    "A mouse looks for cheese in a 16 x 16 maze.\n"
    "BFS finds the path with the fewest moves.\n"
    "The blind mouse explores randomly, for comparison.\n\n"
    "Place the mouse, cheese and obstacles, then press Run."
)

mouse = (0, 0)
cheese = (15, 15)
obstacles = set()
mode = "mouse"


anim = {
    "visited": [],
    "path": [],
    "step": 0,
    "running": False,
    "paused": False,
    "blind": False,
}

result = {
    "kind": None,
    "found": False,
    "moves": None,
    "explored": 0,
    "shortest": None,
    "message": "",
}


screen = None
font = None
mouse_img = None
cheese_img = None
maze_frame = None
pause_button = None
result_label = None
mode_buttons = {}

root = tk.Tk()
root.title("Shortest Pathfinder Maze")
root.geometry(f"{WIN_W}x{WIN_H}")
root.resizable(False, False)


def show_error(exc_type, exc_value, exc_tb):
    text = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    print(text)
    messagebox.showerror("Something went wrong", text)


root.report_callback_exception = show_error


def draw_background(canvas, width, height):
    for x in range(0, width, 10):
        t = x / width
        rgb = (int(255 - 105 * t), int(243 - 43 * t), int(214 + 24 * t))
        canvas.create_rectangle(x, 0, x + 10, height,
                                fill="#%02x%02x%02x" % rgb, outline="")
    canvas.create_rectangle(0, height - GRASS_H, width, height, fill="#8DB65A", outline="")

    for x in range(0, width, 40):
        canvas.create_oval(x - 20, height - 75, x + 30, height - 45, outline="",
                           fill=random.choice(["#7FAA4C", "#98C265", "#86B352"]))

    for x in range(15, width, 90):
        canvas.create_oval(x, height - 30, x + 7, height - 23,
                           fill="#F4C430", outline="")


def make_button(parent, text, command, width):
    btn = tk.Label(parent, text=text, bg=GREEN, fg=TEXT, cursor="hand2",
                   font=("Arial", 10, "bold"), width=width, pady=6,
                   highlightthickness=2, highlightbackground=BORDER)
    btn.bind("<Button-1>", lambda _: command())
    return btn


def build_grid():
    grid = maze_model.create_grid()
    for (row, col) in obstacles:
        grid[row][col] = bfs.WALL
    grid = maze_model.place_mouse(grid, mouse)
    grid = maze_model.place_cheese(grid, cheese)
    return grid


def reset_animation():
    anim["visited"] = []
    anim["path"] = []
    anim["step"] = 0
    anim["running"] = False
    anim["paused"] = False
    anim["blind"] = False
    pause_button.config(text="PAUSE")
    clear_result()
    display_results()


def set_mode(new_mode):
    global mode
    mode = new_mode
    for name in mode_buttons:
        if name == new_mode:
            mode_buttons[name].config(bg=SELECTED, relief="sunken")
        else:
            mode_buttons[name].config(bg=GREEN, relief="flat")


def load_icon(filename):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    try:
        image = pygame.image.load(path).convert_alpha()
    except (pygame.error, FileNotFoundError):
        return None

    image = image.subsurface(image.get_bounding_rect()).copy()

    width, height = image.get_size()
    scale = ICON / max(width, height)
    new_size = (max(1, int(width * scale)), max(1, int(height * scale)))
    return pygame.transform.smoothscale(image, new_size)


def draw_piece(image, letter, cell):
    row, col = cell
    if image is not None:
        x = col * CELL + (CELL - image.get_width()) // 2
        y = row * CELL + (CELL - image.get_height()) // 2
        screen.blit(image, (x, y))
    else:
        text = font.render(letter, True, BLACK)
        screen.blit(text, (col * CELL + 11, row * CELL + 9))


def display_maze():
    screen.fill(PANEL)

    step = anim["step"]
    visited_count = min(step, len(anim["visited"]))
    path_count = max(0, step - len(anim["visited"]))

    for (row, col) in anim["visited"][:visited_count]:
        pygame.draw.rect(screen, YELLOW, (col * CELL, row * CELL, CELL, CELL))

    for (row, col) in anim["path"][:path_count]:
        pygame.draw.rect(screen, BLUE, (col * CELL, row * CELL, CELL, CELL))

    for (row, col) in obstacles:
        pygame.draw.rect(screen, GREEN, (col * CELL, row * CELL, CELL, CELL))

    for i in range(GRID_SIZE + 1):
        pygame.draw.line(screen, GREEN, (i * CELL, 0), (i * CELL, BOARD), 1)
        pygame.draw.line(screen, GREEN, (0, i * CELL), (BOARD, i * CELL), 1)

    pygame.draw.rect(screen, GREEN, (0, 0, BOARD, BOARD), 4)

    mouse_spot = mouse
    if anim["blind"] and step > 0:
        mouse_spot = anim["visited"][visited_count - 1]
    elif path_count > 0:
        mouse_spot = anim["path"][path_count - 1]

    if mouse_spot != cheese:      
        draw_piece(cheese_img, "C", cheese)
    draw_piece(mouse_img, "M", mouse_spot)

    pygame.display.flip()


def run_animation(solver=bfs):
    reset_animation()
    grid = build_grid()
    steps, path, visited_order = solver.solve(grid)

    anim["visited"] = visited_order
    anim["path"] = path
    anim["step"] = 0
    anim["running"] = True

    result["kind"] = "BFS" if solver is bfs else "Dijkstra"
    result["found"] = steps is not None
    result["moves"] = steps
    result["explored"] = len(visited_order)
    display_results()


def run_blind_animation():
    reset_animation()
    grid = build_grid()
    moves, found = bfs.explore(grid)

    anim["visited"] = moves
    anim["path"] = []
    anim["step"] = 0
    anim["running"] = True
    anim["blind"] = True

    shortest, _, _ = bfs.solve(grid)
    result["kind"] = "Blind exploration"
    result["found"] = found
    result["moves"] = max(len(moves) - 1, 0)
    result["explored"] = len(set(moves))
    result["shortest"] = shortest
    display_results()


def update_animation():
    if anim["running"] and not anim["paused"]:
        anim["step"] += 1
        total = len(anim["visited"]) + len(anim["path"])
        if anim["step"] >= total:
            anim["running"] = False
            display_results()


def pause_animation():
    if anim["running"]:
        if anim["paused"]:
            anim["paused"] = False
            pause_button.config(text="PAUSE")
        else:
            anim["paused"] = True
            pause_button.config(text="RESUME")
        display_results()


def on_cell_click(pos):
    global mouse, cheese

    x, y = pos
    if x >= BOARD or y >= BOARD:
        return

    col = x // CELL
    row = y // CELL
    cell = (row, col)

    reset_animation()      

    if mode == "mouse":
        if cell != cheese and cell not in obstacles:
            mouse = cell
        else:
            result["message"] = "Can't place the mouse on the\ncheese or on an obstacle."
    elif mode == "cheese":
        if cell != mouse and cell not in obstacles:
            cheese = cell
        else:
            result["message"] = "Can't place the cheese on the\nmouse or on an obstacle."
    elif mode == "obstacle":
        if not edit_maze.add_obstacle(obstacles, cell, mouse, cheese):
            result["message"] = "Can't place an obstacle on the\nmouse or on the cheese."
    elif mode == "remove":
        edit_maze.remove_obstacle(obstacles, cell)

    display_maze()
    check_reachable()

def randomize():
    reset_animation()
    edit_maze.regenerate_maze(obstacles, mouse, cheese)
    display_maze()
    check_reachable()


def clear():
    reset_animation()
    edit_maze.clear_maze(obstacles)
    display_maze()

def clear_result(message=""):
    result["kind"] = None
    result["found"] = False
    result["moves"] = None
    result["explored"] = 0
    result["shortest"] = None
    result["message"] = message


def moves_text(count):
    return str(count) + (" move" if count == 1 else " moves")


def check_reachable():
    steps, _, _ = bfs.solve(build_grid())
    if steps is None:
        warning = "No valid path.\nThe cheese cannot be reached."
        if result["message"]:
            result["message"] += "\n\n" + warning
        else:
            result["message"] = warning
    display_results()


def display_results():
    if result_label is None:
        return

    if result["kind"] is None:
        hint = "Place the mouse, cheese and\nobstacles, then choose a solver."
        result_label.config(text=result["message"] or hint)
        return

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

    result_label.config(text="\n".join(lines))

def open_game():
    global screen, font, mouse_img, cheese_img, maze_frame, pause_button, result_label


    root.geometry(f"{GAME_W}x{GAME_H}")
    canvas = tk.Canvas(root, width=GAME_W, height=GAME_H, highlightthickness=0)
    canvas.place(x=0, y=0)
    draw_background(canvas, GAME_W, GAME_H)

    maze_border = tk.Frame(root, bg=BORDER, width=BOARD + 12, height=BOARD + 12)
    maze_frame = tk.Frame(root, width=BOARD, height=BOARD, bg="white")

    side_frame = tk.Frame(root, bg=PANEL, highlightthickness=2, highlightbackground=BORDER)


    customize_frame = tk.LabelFrame(side_frame, text="CUSTOMIZE", bg=PANEL, fg=TEXT,
                                    font=("Arial", 10, "bold"), bd=2, relief="groove")
    customize_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")

    mode_buttons["mouse"] = make_button(customize_frame, "PLACE MOUSE",
                                        lambda: set_mode("mouse"), 16)
    mode_buttons["cheese"] = make_button(customize_frame, "PLACE CHEESE",
                                         lambda: set_mode("cheese"), 16)
    mode_buttons["obstacle"] = make_button(customize_frame, "PLACE OBSTACLE",
                                           lambda: set_mode("obstacle"), 16)
    mode_buttons["remove"] = make_button(customize_frame, "REMOVE OBSTACLE",
                                         lambda: set_mode("remove"), 16)

    mode_buttons["mouse"].grid(row=0, column=0, padx=3, pady=3)
    mode_buttons["cheese"].grid(row=0, column=1, padx=3, pady=3)
    mode_buttons["obstacle"].grid(row=1, column=0, padx=3, pady=3)
    mode_buttons["remove"].grid(row=1, column=1, padx=3, pady=3)

    controls_frame = tk.LabelFrame(side_frame, text="CONTROLS", bg=PANEL, fg=TEXT,
                                   font=("Arial", 10, "bold"), bd=2, relief="groove")
    controls_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

    solve_button = make_button(controls_frame, "SOLVE USING BFS", run_animation, 34)
    dijkstra_button = make_button(controls_frame, "SOLVE USING DIJKSTRA",
                                  lambda: run_animation(dijkstra), 34)
    blind_button = make_button(controls_frame, "RUN BLIND EXPLORATION", run_blind_animation, 34)
    pause_button = make_button(controls_frame, "PAUSE", pause_animation, 34)
    random_button = make_button(controls_frame, "RANDOMIZE", randomize, 16)
    clear_button = make_button(controls_frame, "CLEAR", clear, 16)

    solve_button.grid(row=0, column=0, columnspan=2, padx=3, pady=3)
    dijkstra_button.grid(row=1, column=0, columnspan=2, padx=3, pady=3)
    blind_button.grid(row=2, column=0, columnspan=2, padx=3, pady=3)
    random_button.grid(row=3, column=0, padx=3, pady=3)
    clear_button.grid(row=3, column=1, padx=3, pady=3)
    pause_button.grid(row=4, column=0, columnspan=2, padx=3, pady=3)

    result_frame = tk.LabelFrame(side_frame, text="RESULT", bg=PANEL, fg=TEXT,
                                 font=("Arial", 10, "bold"), bd=2, relief="groove")
    result_frame.grid(row=2, column=0, padx=10, pady=(5, 10), sticky="ew")

    result_label = tk.Label(result_frame, text="", bg=PANEL, fg=TEXT, 
                            width=38, height=9, anchor="nw", justify="left")
    result_label.pack(padx=5, pady=5)

    root.update_idletasks()
    side_w = side_frame.winfo_reqwidth()
    side_h = side_frame.winfo_reqheight()
    gap = 40
    sky_h = GAME_H - GRASS_H
    left = (GAME_W - (BOARD + gap + side_w)) // 2
    top = (sky_h - BOARD) // 2

    maze_border.place(x=left - 6, y=top - 6)
    maze_frame.place(x=left, y=top)
    side_frame.place(x=left + BOARD + gap, y=(sky_h - side_h) // 2)

    root.update()  

    if sys.platform != "darwin":
        os.environ["SDL_WINDOWID"] = str(maze_frame.winfo_id())
    pygame.init()
    screen = pygame.display.set_mode((BOARD, BOARD))
    font = pygame.font.SysFont(None, 28)
    mouse_img = load_icon("mouse.png")
    cheese_img = load_icon("cheese.png")

    maze_frame.bind("<Button-1>", lambda event: on_cell_click((event.x, event.y)))

    set_mode("mouse")
    game_tick()


def game_tick():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            close_program()
            return
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            on_cell_click(event.pos)

    update_animation()
    display_maze()
    root.after(1000 // FPS, game_tick)


def close_program():
    if pygame.get_init():
        pygame.quit()
    root.destroy()


class MainMenu:
    def __init__(self, root):
        self.root = root

        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H, highlightthickness=0)
        canvas.pack()
        draw_background(canvas, WIN_W, WIN_H)
        canvas.create_text(WIN_W // 2, 140, text="SHORTEST PATHFINDER MAZE",
                           font=("Comic Sans MS", 38, "bold"), fill=TEXT)
        canvas.create_text(WIN_W // 2, 200, text="GROUP 4",
                           font=("Comic Sans MS", 20, "bold"), fill=TEXT)

        buttons = [
            ("START", GREEN, TEXT,      self.start_game),
            ("ABOUT", GREEN, TEXT,      self.show_about),
            ("EXIT",  RED,   "#7A1111", close_program),
        ]
        x = (WIN_W - BTN_W) // 2
        for i, (label, bg, fg, action) in enumerate(buttons):
            self.add_button(label, x, BTN_TOP + i * BTN_GAP, bg, fg, action)

    def add_button(self, text, x, y, bg, fg, action):
        btn = tk.Label(self.root, text=text, bg=bg, fg=fg, cursor="hand2",
                       font=("Arial", 15, "bold"),
                       highlightthickness=2, highlightbackground=BORDER)
        btn.place(x=x, y=y, width=BTN_W, height=BTN_H)
        btn.bind("<Button-1>", lambda _: action())

    def start_game(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.after(100, open_game)

    def show_about(self):
        messagebox.showinfo("About", ABOUT_TEXT)


if __name__ == "__main__":
    root.protocol("WM_DELETE_WINDOW", close_program)
    MainMenu(root)
    root.mainloop()