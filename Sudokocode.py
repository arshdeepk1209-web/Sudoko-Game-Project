"""
Sudoku Solver with N-Queens Style Backtracking — Tkinter App
Enhanced 3D look with colored buttons
Author: ChatGPT
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

# ------------------------- Sudoku Backend -------------------------

def find_empty(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                return r, c
    return None

def valid(board, row, col, val):
    if val in board[row]:
        return False
    if val in [board[r][col] for r in range(9)]:
        return False
    start_r, start_c = 3*(row//3), 3*(col//3)
    for r in range(start_r, start_r+3):
        for c in range(start_c, start_c+3):
            if board[r][c] == val:
                return False
    return True

def nqueens_sudoku_solver(board):
    empty = find_empty(board)
    if not empty:
        return True
    r, c = empty
    for val in range(1, 10):
        if valid(board, r, c, val):
            board[r][c] = val
            if nqueens_sudoku_solver(board):
                return True
            board[r][c] = 0
    return False

def sudoku_hint(board):
    empty = find_empty(board)
    if not empty:
        return None
    r, c = empty
    for val in range(1, 10):
        if valid(board, r, c, val):
            return r, c, val
    return None

def check_board(board):
    for r in range(9):
        vals = [v for v in board[r] if v != 0]
        if len(vals) != len(set(vals)):
            return f'Duplicate in row {r+1}'
    for c in range(9):
        vals = [board[r][c] for r in range(9) if board[r][c] != 0]
        if len(vals) != len(set(vals)):
            return f'Duplicate in column {c+1}'
    for br in range(3):
        for bc in range(3):
            vals = []
            for r in range(br*3, br*3+3):
                for c in range(bc*3, bc*3+3):
                    if board[r][c] != 0:
                        vals.append(board[r][c])
            if len(vals) != len(set(vals)):
                return f'Duplicate in box {br*3+bc+1}'
    return 'No conflicts found'

# ------------------------- GUI Application -------------------------

class Sudoku3DApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Sudoku Solver - 3D Look & Colors')
        self.geometry('550x600')
        self.resizable(False, False)
        self.config(bg='#f5f5f5')
        self.cells = [[None]*9 for _ in range(9)]
        self.given = [[False]*9 for _ in range(9)]
        self._build_ui()
        self.load_sample()

    def _build_ui(self):
        self.canvas = tk.Canvas(self, width=450, height=450, bg='#e8e8e8', highlightthickness=0)
        self.canvas.pack(pady=20)
        self.cell_size = 50
        self._draw_board_grid()
        self._place_cells()

        # Buttons with colors
        btn_frame = tk.Frame(self, bg='#f5f5f5')
        btn_frame.pack(pady=10)

        self._create_button(btn_frame, 'Solve', self.solve_thread, '#4CAF50').grid(row=0, column=0, padx=5)
        self._create_button(btn_frame, 'Hint', self.hint, '#2196F3').grid(row=0, column=1, padx=5)
        self._create_button(btn_frame, 'Check', self.check, '#FF9800').grid(row=0, column=2, padx=5)
        self._create_button(btn_frame, 'Clear', self.clear_board, '#f44336').grid(row=0, column=3, padx=5)
        self._create_button(btn_frame, 'Load Sample', self.load_sample, '#9C27B0').grid(row=0, column=4, padx=5)

        self.status = tk.Label(self, text='Ready', font=('Helvetica', 12), bg='#f5f5f5', fg='#333')
        self.status.pack(pady=10)

    def _create_button(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, command=command, bg=color, fg='white', activebackground='white', activeforeground=color,
                        font=('Helvetica', 10, 'bold'), bd=0, relief='raised', width=10)
        # hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg='white', fg=color))
        btn.bind("<Leave>", lambda e: btn.config(bg=color, fg='white'))
        return btn

    def _draw_board_grid(self):
        for i in range(10):
            width = 3 if i % 3 == 0 else 1
            color = '#333' if i % 3 == 0 else '#555'
            self.canvas.create_line(0, i*self.cell_size, 450, i*self.cell_size, width=width, fill=color)
            self.canvas.create_line(i*self.cell_size, 0, i*self.cell_size, 450, width=width, fill=color)

    def _place_cells(self):
        for r in range(9):
            for c in range(9):
                x, y = c*self.cell_size, r*self.cell_size
                ent = tk.Entry(self.canvas, width=2, font=('Helvetica', 18, 'bold'), justify='center', bd=0, bg='#ffffff')
                self.canvas.create_window(x+2, y+2, anchor='nw', window=ent, width=self.cell_size-4, height=self.cell_size-4)
                self.cells[r][c] = ent

    def read_board(self):
        board = [[0]*9 for _ in range(9)]
        for r in range(9):
            for c in range(9):
                val = self.cells[r][c].get().strip()
                if val.isdigit():
                    board[r][c] = int(val)
        return board

    def write_board(self, board, hint_cell=None):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, 'end')
                if board[r][c] != 0:
                    self.cells[r][c].insert(0, str(board[r][c]))
                    if hint_cell and (r, c) == hint_cell:
                        self.cells[r][c].config(fg='green', bg='#d0f0c0')
                    elif self.given[r][c]:
                        self.cells[r][c].config(fg='blue', bg='#f0f0ff')
                    else:
                        self.cells[r][c].config(fg='black', bg='#fff')
                else:
                    self.cells[r][c].config(fg='black', bg='#fff')

    def solve_thread(self):
        board = self.read_board()
        def worker():
            start = time.time()
            if nqueens_sudoku_solver(board):
                self.after(0, lambda: self.write_board(board))
                dur = time.time() - start
                self.status.config(text=f'Solved in {dur:.3f}s')
            else:
                self.status.config(text='No solution found')
        threading.Thread(target=worker, daemon=True).start()

    def hint(self):
        board = self.read_board()
        h = sudoku_hint(board)
        if not h:
            self.status.config(text='No hint available')
            return
        r, c, val = h
        board[r][c] = val
        self.write_board(board, hint_cell=(r,c))
        self.status.config(text=f'Hint: cell ({r+1},{c+1}) = {val}')

    def check(self):
        board = self.read_board()
        result = check_board(board)
        self.status.config(text=result)

    def clear_board(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, 'end')
                self.cells[r][c].config(fg='black', bg='#fff')
                self.given[r][c] = False
        self.status.config(text='Cleared')

    def load_sample(self):
        sample = [
            [0,0,0,2,6,0,7,0,1],
            [6,8,0,0,7,0,0,9,0],
            [1,9,0,0,0,4,5,0,0],
            [8,2,0,1,0,0,0,4,0],
            [0,0,4,6,0,2,9,0,0],
            [0,5,0,0,0,3,0,2,8],
            [0,0,9,3,0,0,0,7,4],
            [0,4,0,0,5,0,0,3,6],
            [7,0,3,0,1,8,0,0,0]
        ]
        self.write_board(sample)
        for r in range(9):
            for c in range(9):
                if sample[r][c] != 0:
                    self.given[r][c] = True
        self.status.config(text='Loaded sample puzzle')

if __name__ == '__main__':
    app = Sudoku3DApp()
    app.mainloop()
