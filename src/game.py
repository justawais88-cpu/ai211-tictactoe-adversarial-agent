"""Game rules for generalised Tic-Tac-Toe (n x n board, k in a row to win).

Board representation follows the AI-211 Lab 8 notebook: a flat list of cells,
each " ", "X" or "O", numbered left-to-right, top-to-bottom.
X is the MAX player and O is the MIN player.
"""

WIN = 10_000          # utility of a win (from X's point of view), see utility()


class Game:
    def __init__(self, n=3, k=None):
        self.n = n                      # board side length
        self.k = k if k is not None else n   # marks in a row needed to win
        self.size = n * n
        self.lines = self._make_lines()

    def _make_lines(self):
        """All sets of k consecutive cells (rows, columns, both diagonals)."""
        n, k, lines = self.n, self.k, []
        for r in range(n):
            for c in range(n):
                for dr, dc in [(0, 1), (1, 0), (1, 1), (1, -1)]:
                    end_r, end_c = r + dr * (k - 1), c + dc * (k - 1)
                    if 0 <= end_r < n and 0 <= end_c < n:
                        lines.append(tuple((r + dr * i) * n + (c + dc * i) for i in range(k)))
        return lines

    def empty_board(self):
        return [" "] * self.size

    def winner(self, board):
        """Return 'X' or 'O' if someone completed a line, otherwise None."""
        for line in self.lines:
            first = board[line[0]]
            if first != " " and all(board[i] == first for i in line):
                return first
        return None

    def available_moves(self, board):
        return [i for i, cell in enumerate(board) if cell == " "]

    def is_terminal(self, board):
        return self.winner(board) is not None or " " not in board

    def utility(self, board, ply=0):
        """+WIN-ply if X won, -(WIN-ply) if O won, 0 for a draw.
        Subtracting `ply` makes the agent prefer quick wins and slow losses."""
        w = self.winner(board)
        if w == "X":
            return WIN - ply
        if w == "O":
            return -(WIN - ply)
        return 0

    def print_board(self, board):
        cells = [c if c != " " else str(i) for i, c in enumerate(board)]
        width = len(str(self.size - 1))
        for r in range(self.n):
            row = cells[r * self.n:(r + 1) * self.n]
            print(" " + " | ".join(c.rjust(width) for c in row))
            if r < self.n - 1:
                print("-" + "-+-".join("-" * width for _ in range(self.n)) + "-")


def other(player):
    return "O" if player == "X" else "X"
