"""Players and a game loop. A player is a function (board, mark) -> move."""
import random

from game import other
from ordering import ORDERINGS
from search import choose_move


class Agent:
    """Search-based player. Keeps a running count of positions examined."""

    def __init__(self, game, algo="alphabeta", depth=99, order="natural", seed=None, name=None):
        self.game, self.algo, self.depth = game, algo, depth
        self.order = ORDERINGS[order]
        self.rng = random.Random(seed) if seed is not None else None
        self.nodes = 0
        self.moves_made = 0
        self.name = name or f"{algo}(d={depth},{order})"

    def __call__(self, board, mark):
        move, _, nodes = choose_move(self.game, board, mark, self.algo, self.depth,
                                     self.order, self.rng)
        self.nodes += nodes
        self.moves_made += 1
        return move

    @property
    def nodes_per_move(self):
        return self.nodes / max(1, self.moves_made)


class RandomPlayer:
    def __init__(self, game, seed=None):
        self.game, self.rng, self.name = game, random.Random(seed), "random"

    def __call__(self, board, mark):
        return self.rng.choice(self.game.available_moves(board))


class HumanPlayer:
    def __init__(self, game):
        self.game, self.name = game, "human"

    def __call__(self, board, mark):
        legal = self.game.available_moves(board)
        while True:
            text = input(f"Your move ({mark}), choose from {legal}: ")
            if text.strip().isdigit() and int(text) in legal:
                return int(text)
            print("Illegal move, try again.")


def play_game(game, player_x, player_o, show=False):
    """Play one game; return 'X', 'O' or None for a draw."""
    board = game.empty_board()
    turn = "X"
    while not game.is_terminal(board):
        move = (player_x if turn == "X" else player_o)(board, turn)
        board[move] = turn
        if show:
            print(f"{turn} plays {move}")
            game.print_board(board)
            print()
        turn = other(turn)
    return game.winner(board)
