"""Minimax and Alpha-Beta search for two-player zero-sum games.

Both functions can be depth-limited: when `depth` reaches 0 the position is
scored with `evaluate` instead of searching to the end of the game.
`stats["nodes"]` counts the positions examined, as in the lab notebook.
"""
from evaluation import evaluate
from game import other
from ordering import natural

INF = float("inf")


def minimax(game, board, player, depth, stats, ply=1):
    """Minimax value of `board` with `player` to move (X = MAX, O = MIN).
    depth = remaining look-ahead (use a large number for a full search)."""
    stats["nodes"] += 1
    if game.is_terminal(board):
        return game.utility(board, ply)
    if depth == 0:
        return evaluate(game, board)

    values = []
    for move in game.available_moves(board):
        board[move] = player                                    # try the move
        values.append(minimax(game, board, other(player), depth - 1, stats, ply + 1))
        board[move] = " "                                       # undo it
    return max(values) if player == "X" else min(values)


def alphabeta(game, board, player, depth, alpha, beta, stats, order=natural, ply=1):
    """Same value as minimax(), but skips branches once alpha >= beta."""
    stats["nodes"] += 1
    if game.is_terminal(board):
        return game.utility(board, ply)
    if depth == 0:
        return evaluate(game, board)

    if player == "X":                                           # MAX node
        best = -INF
        for move in order(game, board, player):
            board[move] = "X"
            best = max(best, alphabeta(game, board, "O", depth - 1, alpha, beta, stats, order, ply + 1))
            board[move] = " "
            alpha = max(alpha, best)
            if alpha >= beta:
                stats["cutoffs"] = stats.get("cutoffs", 0) + 1
                break                                           # prune
        return best

    best = INF                                                  # MIN node
    for move in order(game, board, player):
        board[move] = "O"
        best = min(best, alphabeta(game, board, "X", depth - 1, alpha, beta, stats, order, ply + 1))
        board[move] = " "
        beta = min(beta, best)
        if alpha >= beta:
            stats["cutoffs"] = stats.get("cutoffs", 0) + 1
            break                                               # prune
    return best


def choose_move(game, board, player, algo="alphabeta", depth=99, order=natural,
                rng=None):
    """Pick the best move for `player`.
    Returns (move, value, positions_examined).
    If `rng` is given, the root moves are searched in random order, so ties
    between equally good moves are broken randomly (games become varied)."""
    stats = {"nodes": 0}
    best_move = None
    best_value = -INF if player == "X" else INF
    alpha, beta = -INF, INF

    moves = order(game, board, player)
    if rng is not None:
        moves = moves[:]
        rng.shuffle(moves)

    for move in moves:
        board[move] = player
        if algo == "minimax":
            value = minimax(game, board, other(player), depth - 1, stats, ply=2)
        else:
            value = alphabeta(game, board, other(player), depth - 1, alpha, beta, stats, order, ply=2)
        board[move] = " "

        if (player == "X" and value > best_value) or (player == "O" and value < best_value):
            best_value, best_move = value, move
        if algo == "alphabeta":                                 # keep bounds current at the root
            if player == "X":
                alpha = max(alpha, best_value)
            else:
                beta = min(beta, best_value)
    return best_move, best_value, stats["nodes"]
