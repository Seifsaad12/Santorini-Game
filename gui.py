"""Optional Member 6 desktop interface using Python's built-in tkinter.

Run: python gui.py
No pygame dependency. The separate terminal interface is in main.py.
"""

import time
import tkinter as tk
from tkinter import messagebox

from game import (create_game, get_legal_turns, get_legal_moves, place_worker,
                  play_turn, setup_complete)
from alpha_beta import alpha_beta


class SantoriniGUI:
    def __init__(self, root):
        self.root = root
        root.title("Santorini - Human vs AI")
        root.configure(bg="#172b39")

        self.game = create_game()
        self.stage = "setup"
        self.worker_number = None
        self.destination = None
        self.choices = []
        self.ai_is_thinking = False
        self.ai_after_id = None

        header = tk.Frame(root, bg="#172b39")
        header.pack(fill="x", padx=14, pady=10)
        tk.Label(header, text="SANTORINI", font=("Arial", 21, "bold"),
                 bg="#172b39", fg="white").pack(side="left")
        self.depth = tk.IntVar(value=2)
        tk.Label(header, text="AI depth:", bg="#172b39", fg="white").pack(side="left", padx=(24, 4))
        tk.OptionMenu(header, self.depth, 1, 2, 3).pack(side="left")
        self.heuristic = tk.IntVar(value=2)
        tk.Label(header, text="Heuristic:", bg="#172b39", fg="white").pack(side="left", padx=(14, 4))
        tk.OptionMenu(header, self.heuristic, 1, 2).pack(side="left")
        tk.Button(header, text="New Game", command=self.new_game).pack(side="right")

        self.status = tk.Label(root, text="Place H1 (click an empty cell)",
                               bg="#172b39", fg="#f4f1e9", font=("Arial", 12))
        self.status.pack(pady=4)
        self.grid_frame = tk.Frame(root, bg="#172b39")
        self.grid_frame.pack(padx=18, pady=12)
        self.buttons = []
        for row in range(5):
            row_buttons = []
            for col in range(5):
                button = tk.Button(self.grid_frame, text="0", width=6, height=3,
                                   font=("Arial", 12, "bold"), relief="raised",
                                   command=lambda r=row, c=col: self.cell_clicked(r, c))
                button.grid(row=row, column=col, padx=2, pady=2)
                row_buttons.append(button)
            self.buttons.append(row_buttons)

        self.details = tk.Label(root, text="H1/H2 = Human | A1/A2 = AI | L0..L3 = Height | D = Dome",
                                bg="#172b39", fg="#c1d3df", font=("Arial", 10))
        self.details.pack(pady=(0, 12))
        self.refresh()

    def new_game(self):
        if self.ai_after_id is not None:
            self.root.after_cancel(self.ai_after_id)
            self.ai_after_id = None
        self.game = create_game()
        self.stage = "setup"
        self.worker_number = None
        self.destination = None
        self.choices = []
        self.ai_is_thinking = False
        self.status.config(text="Place H1 (click an empty cell)")
        self.refresh()

    def refresh(self):
        colors = ["#d6ead6", "#beddbb", "#9bc79a", "#74a7a4", "#64748b"]
        for row in range(5):
            for col in range(5):
                level = self.game["board"][row][col]
                label = "D" if level == 4 else "L" + str(level)
                background = colors[level]
                foreground = "#1d3140"
                for player in ["human", "ai"]:
                    for worker_number in range(2):
                        if self.game["workers"][player][worker_number] == (row, col):
                            prefix = "H" if player == "human" else "A"
                            label = prefix + str(worker_number + 1) + "\nL" + str(level)
                            background = "#3b82f6" if player == "human" else "#ef7358"
                            foreground = "white"
                if (row, col) in self.choices:
                    background = "#facc15"
                    foreground = "#1f2937"
                self.buttons[row][col].configure(text=label, bg=background,
                                                  activebackground=background,
                                                  fg=foreground)

    def choose_ai_placement(self):
        preferred = [(1, 3), (3, 1), (3, 3), (1, 1), (0, 4), (4, 0)]
        for worker_number in range(2):
            for row, col in preferred:
                if place_worker(self.game, "ai", worker_number, row, col):
                    break

    def cell_clicked(self, row, col):
        if self.game["winner"] is not None or self.ai_is_thinking:
            return
        position = (row, col)

        if self.stage == "setup":
            number = 0 if self.game["workers"]["human"][0] is None else 1
            if not place_worker(self.game, "human", number, row, col):
                self.status.config(text="Cell occupied. Choose another empty cell.")
                return
            if number == 0:
                self.status.config(text="Place H2 (click another empty cell)")
            else:
                self.choose_ai_placement()
                self.stage = "select_worker"
                self.status.config(text="Your turn: click H1 or H2")
            self.refresh()
            return

        if self.stage == "select_worker":
            for number in range(2):
                if self.game["workers"]["human"][number] == position:
                    turns = [turn for turn in get_legal_turns(self.game, "human")
                             if turn[0] == number]
                    self.worker_number = number
                    self.choices = sorted(set(turn[1] for turn in turns))
                    self.stage = "select_move"
                    self.status.config(text="Choose a highlighted destination")
                    self.refresh()
                    return
            self.status.config(text="Click one of your workers (H1 or H2)")
            return

        if self.stage == "select_move":
            if position not in self.choices:
                self.stage = "select_worker"
                self.choices = []
                self.status.config(text="Move canceled. Choose H1 or H2")
                self.refresh()
                return
            self.destination = position
            matching = [turn for turn in get_legal_turns(self.game, "human")
                        if turn[0] == self.worker_number and turn[1] == position]
            if any(turn[2] is None for turn in matching):
                self.finish_human_turn(None)
                return
            self.choices = sorted(set(turn[2] for turn in matching))
            self.stage = "select_build"
            self.status.config(text="Choose a highlighted cell to BUILD on")
            self.refresh()
            return

        if self.stage == "select_build":
            if position not in self.choices:
                self.status.config(text="Choose a yellow building cell")
                return
            self.finish_human_turn(position)

    def finish_human_turn(self, build_position):
        move_row, move_col = self.destination
        if build_position is None:
            success = play_turn(self.game, "human", self.worker_number, move_row, move_col)
        else:
            build_row, build_col = build_position
            success = play_turn(self.game, "human", self.worker_number,
                                move_row, move_col, build_row, build_col)
        if not success:
            messagebox.showerror("Invalid Turn", "The complete move/build turn is illegal.")
            self.stage = "select_worker"
            self.choices = []
            self.refresh()
            return
        self.choices = []
        self.stage = "select_worker"
        self.refresh()
        if self.game["winner"] is not None:
            self.end_game()
        else:
            self.ai_is_thinking = True
            self.status.config(text="AI is choosing its next turn...")
            self.ai_after_id = self.root.after(30, self.ai_turn)

    def ai_turn(self):
        self.ai_after_id = None
        if self.game["current_player"] != "ai":
            self.ai_is_thinking = False
            return
        if self.game["winner"] is not None:
            self.ai_is_thinking = False
            self.end_game()
            return
        start = time.perf_counter()
        result = alpha_beta(self.game, self.depth.get(), self.heuristic.get())
        elapsed = time.perf_counter() - start
        turn = result["turn"]
        if turn is None:
            self.game["winner"] = "human"
        else:
            worker_number, destination, build_position = turn
            if build_position is None:
                success = play_turn(self.game, "ai", worker_number,
                                    destination[0], destination[1])
            else:
                success = play_turn(self.game, "ai", worker_number,
                                    destination[0], destination[1],
                                    build_position[0], build_position[1])
            if not success:
                raise RuntimeError("AI generated an invalid turn")
        self.ai_is_thinking = False
        self.status.config(text="Your turn: choose H1 or H2 | AI explored " +
                                str(result["nodes"]) + " nodes (H" + str(self.heuristic.get()) + ") in %.2fs" % elapsed)
        self.refresh()
        if self.game["winner"] is not None:
            self.end_game()

    def end_game(self):
        self.status.config(text="GAME OVER: " + self.game["winner"].upper() + " wins!")
        messagebox.showinfo("Santorini", self.game["winner"].upper() + " wins!")


def main():
    root = tk.Tk()
    SantoriniGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
