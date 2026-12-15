"""Heuristic evaluation function for non-terminal positions.

Idea: a line (row/column/diagonal) that still contains only one player's marks
is a winning chance for that player. The more marks already in it, the better.
    score = sum over open lines of  +10^(m-1) for X with m marks
                                    -10^(m-1) for O with m marks
Lines containing both X and O are dead and count 0.
The value is always from X's (MAX's) point of view.
"""


def evaluate(game, board):
    score = 0
    for line in game.lines:
        marks = [board[i] for i in line]
        x, o = marks.count("X"), marks.count("O")
        if x and not o:
            score += 10 ** (x - 1)
        elif o and not x:
            score -= 10 ** (o - 1)
    return score
