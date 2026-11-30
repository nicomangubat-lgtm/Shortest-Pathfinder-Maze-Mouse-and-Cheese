import random
import tkinter as tk
from tkinter import messagebox

WIN_W, WIN_H = 1100, 620
BTN_W, BTN_H, BTN_GAP, BTN_TOP = 400, 56, 80, 260

GREEN, BORDER, TEXT, RED = "#A3B574", "#A9BF7B", "#4F6F14", "#E05252"

ABOUT_TEXT = (
    "Shortest Pathfinder Maze - By Group 4\n\n"
    "A mouse looks for cheese in a 16 x 16 maze.\n"
    "BFS finds the path with the fewest moves.\n"
    "The blind mouse explores randomly, for comparison.\n\n"
    "Place the mouse, cheese and obstacles, then press Run."
)


def draw_background(canvas):
    
    # sky gradient
    for x in range(0, WIN_W, 10):                      
        t = x / WIN_W
        rgb = (int(255 - 105 * t), int(243 - 43 * t), int(214 + 24 * t))
        canvas.create_rectangle(x, 0, x + 10, WIN_H,
                                fill="#%02x%02x%02x" % rgb, outline="")
    canvas.create_rectangle(0, WIN_H - 60, WIN_W, WIN_H, fill="#8DB65A", outline="")

    # grass bumps
    for x in range(0, WIN_W, 40):                      
        canvas.create_oval(x - 20, WIN_H - 75, x + 30, WIN_H - 45, outline="",
                           fill=random.choice(["#7FAA4C", "#98C265", "#86B352"]))

    # flowers
    for x in range(15, WIN_W, 90):                    
        canvas.create_oval(x, WIN_H - 30, x + 7, WIN_H - 23,
                           fill="#F4C430", outline="")

class MainMenu:
    def __init__(self, root):
        self.root = root
        root.title("Shortest Pathfinder Maze")
        root.geometry(f"{WIN_W}x{WIN_H}")
        root.resizable(False, False)

        canvas = tk.Canvas(root, width=WIN_W, height=WIN_H, highlightthickness=0)
        canvas.pack()
        draw_background(canvas)
        canvas.create_text(WIN_W // 2, 140, text="SHORTEST PATHFINDER MAZE",
                           font=("Comic Sans MS", 38, "bold"), fill=TEXT)
        canvas.create_text(WIN_W // 2, 200, text="GROUP 4",
                           font=("Comic Sans MS", 20, "bold"), fill=TEXT)

        # (label, bg, fg, action)
        buttons = [                       
            ("START", GREEN, TEXT,      self.start_game),
            ("ABOUT", GREEN, TEXT,      self.show_about),
            ("EXIT",  RED,   "#7A1111", root.destroy),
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
        messagebox.showinfo("Start")

    def show_about(self):
        messagebox.showinfo("About", ABOUT_TEXT)

if __name__ == "__main__":
    root = tk.Tk()
    MainMenu(root)
    root.mainloop()