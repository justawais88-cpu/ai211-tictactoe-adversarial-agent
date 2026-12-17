"""Play against the agent in the terminal:  python play.py [--n 3] [--depth 99] [--human-first]"""
import argparse, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from game import Game
from agents import Agent, HumanPlayer, play_game

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, default=3, help="board size (n x n, n in a row wins)")
p.add_argument("--depth", type=int, default=99, help="search depth (99 = search to the end)")
p.add_argument("--order", default="center_first", help="move ordering")
p.add_argument("--human-first", action="store_true", help="human plays X (moves first)")
a = p.parse_args()

game = Game(a.n)
ai = Agent(game, "alphabeta", a.depth, a.order, seed=None)
human = HumanPlayer(game)
x, o = (human, ai) if a.human_first else (ai, human)
game.print_board(game.empty_board())
w = play_game(game, x, o, show=True)
print("Result:", "draw" if w is None else f"{w} wins")
print(f"Agent examined {ai.nodes} positions in {ai.moves_made} moves")
