import tkinter as tk
from tkinter import messagebox
import chess

from game import ChessGame
from ai import get_ai_move

PIECE_SYMBOLS = {
    'P': '♙', 'R': '♖', 'N': '♘', 'B': '♗', 'Q': '♕', 'K': '♔',
    'p': '♟', 'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚'
}

LIGHT = "#f0d9b5"
DARK = "#b58863"
SELECTED = "#6fa8dc"
MOVE_HINT = "#6aa84f"
SIZE = 80


class ChessGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Šah vs ChatGPT")

        
        top = tk.Frame(root)
        top.pack(pady=5)

        tk.Button(
            top,
            text="Kreni ponovo",
            font=("Arial", 12),
            command=self.new_game
        ).pack()

        
        self.canvas = tk.Canvas(root, width=SIZE*8, height=SIZE*8)
        self.canvas.pack()

        self.new_game()
        self.canvas.bind("<Button-1>", self.on_click)

    
    def new_game(self):
        self.game = ChessGame()
        self.selected = None
        self.legal_targets = []
        self.ai_thinking = False
        self.player_color = True 
        self.game_over = False
        self.draw_board()

     
    def draw_board(self):
        self.canvas.delete("all")
        board = self.game.board

        for r in range(8):
            for c in range(8):
                x1, y1 = c*SIZE, r*SIZE
                x2, y2 = x1+SIZE, y1+SIZE

                square = chr(ord('a')+c) + str(8-r)
                color = LIGHT if (r+c)%2==0 else DARK
                if square == self.selected:
                    color = SELECTED

                self.canvas.create_rectangle(x1,y1,x2,y2, fill=color, outline="")

                piece = board.piece_at(chess.parse_square(square))
                if piece:
                    self.canvas.create_text(
                        x1+SIZE/2, y1+SIZE/2,
                        text=PIECE_SYMBOLS[piece.symbol()],
                        font=("Arial",48)
                    )

        for target in self.legal_targets:
            col = ord(target[0]) - ord('a')
            row = 8 - int(target[1])
            cx = col*SIZE + SIZE/2
            cy = row*SIZE + SIZE/2
            self.canvas.create_oval(cx-12,cy-12,cx+12,cy+12, fill=MOVE_HINT, outline="")

    
    def on_click(self, event):
        if self.game_over or self.ai_thinking:
            return

        if self.game.board.turn != self.player_color:
            return

        col, row = event.x//SIZE, event.y//SIZE
        if col > 7 or row > 7:
            return

        square = chr(ord('a')+col) + str(8-row)
        board = self.game.board

        if self.selected and square in self.legal_targets:
            move = self.selected + square
            self.selected = None
            self.legal_targets = []

            if self.game.make_move(move):
                self.draw_board()
                if self.check_game_over():
                    return
                self.root.after(300, self.ai_move)
            return

        piece = board.piece_at(chess.parse_square(square))
        if piece and piece.color == board.turn:
            self.selected = square
            self.legal_targets = self.get_legal_targets(square)
        else:
            self.selected = None
            self.legal_targets = []

        self.draw_board()

    def get_legal_targets(self, square):
        board = self.game.board
        from_sq = chess.parse_square(square)
        return [
            chess.square_name(m.to_square)
            for m in board.legal_moves
            if m.from_square == from_sq
        ]

    
    def ai_move(self):
        self.ai_thinking = True

        board = self.game.board
        fen = self.game.get_fen()
        legal_moves = [m.uci() for m in board.legal_moves]

        move = get_ai_move(fen, legal_moves)

        if move:
            self.game.make_move(move)
            self.draw_board()
            self.check_game_over()
        else:
            messagebox.showerror(
                "AI greška",
                "AI nije uspio odabrati potez."
            )

        self.ai_thinking = False

    
    def check_game_over(self):
        board = self.game.board

        if board.is_checkmate():
            winner = "Crni" if board.turn else "Bijeli"
            messagebox.showinfo("Kraj igre", f"Šah-mat! Pobijedio je {winner}.")
            self.game_over = True
            return True

        if board.is_stalemate():
            messagebox.showinfo("Kraj igre", "Pat! Igra je neriješena.")
            self.game_over = True
            return True

        return False
