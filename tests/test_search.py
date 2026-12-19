"""Run:  python -m unittest discover -s tests -v   (from the project root)"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from game import Game, other
from search import minimax, alphabeta, choose_move, INF
from ordering import ORDERINGS
from agents import Agent, RandomPlayer, play_game

G = Game(3)


def reachable_positions(game):
    """All non-terminal positions reachable in real play, with the side to move."""
    seen, stack, out = set(), [(tuple(game.empty_board()), "X")], []
    while stack:
        board, turn = stack.pop()
        if board in seen:
            continue
        seen.add(board)
        b = list(board)
        if game.is_terminal(b):
            continue
        out.append((b, turn))
        for m in game.available_moves(b):
            b[m] = turn
            stack.append((tuple(b), other(turn)))
            b[m] = " "
    return out


class TestRules(unittest.TestCase):
    def test_win_lines(self):
        self.assertEqual(len(Game(3).lines), 8)
        self.assertEqual(len(Game(4).lines), 10)

    def test_winner_and_terminal(self):
        b = ["X", "X", "X", "O", "O", " ", " ", " ", " "]
        self.assertEqual(G.winner(b), "X")
        self.assertTrue(G.is_terminal(b))


class TestSearch(unittest.TestCase):
    def test_empty_board_is_a_draw(self):
        for algo in ("minimax", "alphabeta"):
            _, value, _ = choose_move(G, G.empty_board(), "X", algo)
            self.assertEqual(value, 0)

    def test_minimax_equals_alphabeta_on_every_position(self):
        """Core correctness claim: same value, for every ordering."""
        positions = reachable_positions(G)
        self.assertEqual(len(positions), 4520)       # non-terminal reachable positions
        for board, turn in positions:
            ref = minimax(G, board, turn, 99, {"nodes": 0})
            for name, order in ORDERINGS.items():
                v = alphabeta(G, board, turn, 99, -INF, INF, {"nodes": 0}, order)
                self.assertEqual(v, ref, (board, turn, name))

    def test_takes_immediate_win(self):
        b = ["X", "X", " ", "O", "O", " ", " ", " ", " "]
        self.assertEqual(choose_move(G, b, "X")[0], 2)

    def test_blocks_opponent(self):
        b = ["O", "O", " ", " ", "X", " ", " ", " ", " "]   # X to move, O threatens cell 2
        self.assertEqual(choose_move(G, b, "X")[0], 2)

    def test_alphabeta_never_examines_more_nodes(self):
        _, _, n_mm = choose_move(G, G.empty_board(), "X", "minimax")
        _, _, n_ab = choose_move(G, G.empty_board(), "X", "alphabeta")
        self.assertLess(n_ab, n_mm)


class TestPlay(unittest.TestCase):
    def test_perfect_player_never_loses_to_random(self):
        for seed in range(30):
            x = Agent(G, "alphabeta", 99, "center_first", seed=seed)
            o = RandomPlayer(G, seed)
            self.assertNotEqual(play_game(G, x, o), "O")
            self.assertNotEqual(play_game(G, RandomPlayer(G, seed), Agent(G, "alphabeta", 99, "center_first", seed=seed)), "X")

    def test_perfect_vs_perfect_is_draw(self):
        a = Agent(G, "alphabeta", 99, "natural")
        b = Agent(G, "alphabeta", 99, "natural")
        self.assertIsNone(play_game(G, a, b))


if __name__ == "__main__":
    unittest.main()
