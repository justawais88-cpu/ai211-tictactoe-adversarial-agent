"""Move-ordering strategies. Each takes (game, board, player) and returns the
list of available moves in the order they should be searched.
Alpha-Beta always returns the same value; only the work changes."""
import random

from evaluation import evaluate
from game import other


def natural(game, board, player):
    """Cell index order 0,1,2,... (what the lab notebook uses)."""
    return game.available_moves(board)


def reverse(game, board, player):
    return game.available_moves(board)[::-1]


def center_first(game, board, player):
    """Static ordering: cells closest to the board centre first."""
    c = (game.n - 1) / 2
    def dist(m):
        r, col = divmod(m, game.n)
        return abs(r - c) + abs(col - c)
    return sorted(game.available_moves(board), key=dist)


def make_random(seed):
    rng = random.Random(seed)
    def random_order(game, board, player):
        moves = game.available_moves(board)
        rng.shuffle(moves)
        return moves
    random_order.__name__ = "random"
    return random_order


def _by_eval(game, board, player, best_first):
    """Dynamic ordering: try each move, score the resulting board with the
    evaluation function and sort. MAX (X) likes high scores, MIN (O) low ones."""
    scored = []
    for m in game.available_moves(board):
        board[m] = player
        scored.append((evaluate(game, board), m))
        board[m] = " "
    want_high = (player == "X") == best_first
    scored.sort(key=lambda t: t[0], reverse=want_high)   # stable sort keeps ties in index order
    return [m for _, m in scored]


def heuristic_best_first(game, board, player):
    return _by_eval(game, board, player, True)


def heuristic_worst_first(game, board, player):
    """Deliberately bad ordering - a reference for the 'worst case'."""
    return _by_eval(game, board, player, False)


ORDERINGS = {
    "natural": natural,
    "reverse": reverse,
    "center_first": center_first,
    "heuristic_best": heuristic_best_first,
    "heuristic_worst": heuristic_worst_first,
}
