"""Reproduces every number and figure in the report.   python experiments.py
Outputs go to results/ (CSV files and PNG figures). Fixed seeds -> repeatable."""
import csv, os, sys, time, statistics
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from game import Game
from search import minimax, alphabeta, choose_move, INF
from ordering import ORDERINGS, make_random
from agents import Agent, RandomPlayer, play_game
from test_search import reachable_positions

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(OUT, exist_ok=True)
G3, G4 = Game(3), Game(4)


def save_csv(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


# ---------------------------------------------------------------- E1
def exp1_minimax_vs_alphabeta():
    """Empty 3x3 board: nodes and time for Minimax vs Alpha-Beta (natural order)."""
    rows = []
    for algo in ("minimax", "alphabeta"):
        t = time.perf_counter()
        move, value, nodes = choose_move(G3, G3.empty_board(), "X", algo)
        rows.append([algo, move, value, nodes, round(time.perf_counter() - t, 3)])
    save_csv("e1_empty_board.csv", ["algorithm", "move", "value", "nodes", "seconds"], rows)
    print("E1", rows)
    return rows


# ---------------------------------------------------------------- E2
def exp2_move_ordering():
    """Effect of move ordering on Alpha-Beta work (3x3, full depth)."""
    positions = reachable_positions(G3)
    orders = dict(ORDERINGS)
    rows = []
    for name, order in orders.items():
        empty = {"nodes": 0}
        alphabeta(G3, G3.empty_board(), "X", 99, -INF, INF, empty, order)
        total = 0
        for b, turn in positions:
            s = {"nodes": 0}
            alphabeta(G3, b, turn, 99, -INF, INF, s, order)
            total += s["nodes"]
        rows.append([name, empty["nodes"], round(total / len(positions), 1)])
    # random ordering: average over 20 seeds
    e_runs, a_runs = [], []
    for seed in range(20):
        order = make_random(seed)
        s = {"nodes": 0}
        alphabeta(G3, G3.empty_board(), "X", 99, -INF, INF, s, order)
        e_runs.append(s["nodes"])
        tot = 0
        for b, turn in positions:
            s = {"nodes": 0}
            alphabeta(G3, b, turn, 99, -INF, INF, s, order)
            tot += s["nodes"]
        a_runs.append(tot / len(positions))
    rows.append(["random (mean of 20 seeds)", round(statistics.mean(e_runs)), round(statistics.mean(a_runs), 1)])
    # minimax reference
    s = {"nodes": 0}
    minimax(G3, G3.empty_board(), "X", 99, s)
    rows.append(["minimax (reference)", s["nodes"], ""])
    save_csv("e2_move_ordering.csv", ["ordering", "nodes_empty_board", "mean_nodes_all_positions"], rows)
    print("E2"); [print("  ", r) for r in rows]
    return rows


# ---------------------------------------------------------------- E3
def match(game, make_x, make_o, n_games, seed0):
    res = {"X": 0, "O": 0, None: 0}
    for g in range(n_games):
        res[play_game(game, make_x(seed0 + g), make_o(seed0 + g))] += 1
    return res


def exp3_depth_3x3():
    """Depth-limited Alpha-Beta (heuristic eval) on 3x3 vs random and vs perfect play."""
    rows = []
    N = 100
    for d in range(1, 10):
        mk = lambda seed, d=d: Agent(G3, "alphabeta", d, "center_first", seed=seed)
        perfect = lambda seed: Agent(G3, "alphabeta", 99, "center_first", seed=1000 + seed)
        rnd = lambda seed: RandomPlayer(G3, seed)
        # as X and as O against random
        ax = match(G3, mk, rnd, N, 0); ao = match(G3, rnd, mk, N, 500)
        w_r = ax["X"] + ao["O"]; l_r = ax["O"] + ao["X"]; d_r = ax[None] + ao[None]
        # against the perfect agent
        px = match(G3, mk, perfect, N, 0); po = match(G3, perfect, mk, N, 500)
        w_p = px["X"] + po["O"]; l_p = px["O"] + po["X"]; d_p = px[None] + po[None]
        # nodes per move in a game vs random
        probe = Agent(G3, "alphabeta", d, "center_first", seed=1)
        for g in range(20):
            play_game(G3, probe, RandomPlayer(G3, g)); play_game(G3, RandomPlayer(G3, g), probe)
        rows.append([d, 2 * N, w_r, d_r, l_r, w_p, d_p, l_p, round(probe.nodes_per_move, 1)])
    save_csv("e3_depth_3x3.csv", ["depth", "games_each", "win_vs_random", "draw_vs_random", "loss_vs_random",
                                  "win_vs_perfect", "draw_vs_perfect", "loss_vs_perfect", "nodes_per_move"], rows)
    print("E3"); [print("  ", r) for r in rows]
    return rows


# ---------------------------------------------------------------- E4
def exp4_4x4():
    """4x4 board (4 in a row): the full tree is far too big, so depth limits are essential."""
    rows = []
    positions = {"empty board": G4.empty_board(),
                 "after X:5, O:10": ["X" if i == 5 else "O" if i == 10 else " " for i in range(16)]}
    for pname, b in positions.items():
        turn = "X"
        for d in range(1, 7):
            row = [pname, d]
            for algo, order in [("minimax", "natural"), ("alphabeta", "natural"), ("alphabeta", "heuristic_best")]:
                if algo == "minimax" and d > 4:
                    row.append("")
                    continue
                t = time.perf_counter()
                _, v, n = choose_move(G4, b[:], turn, algo, d, ORDERINGS[order])
                row.append(n)
            rows.append(row)
    save_csv("e4_nodes_4x4.csv", ["position", "depth", "minimax", "alphabeta_natural", "alphabeta_heuristic"], rows)
    print("E4a"); [print("  ", r) for r in rows]

    # playing strength vs random and head to head
    play_rows = []
    N = 30
    for d in (1, 2, 3, 4):
        mk = lambda seed, d=d: Agent(G4, "alphabeta", d, "heuristic_best", seed=seed)
        rnd = lambda seed: RandomPlayer(G4, seed)
        ax = match(G4, mk, rnd, N, 0); ao = match(G4, rnd, mk, N, 500)
        play_rows.append([f"depth {d} vs random", 2 * N, ax["X"] + ao["O"], ax[None] + ao[None], ax["O"] + ao["X"]])
    for d1, d2 in [(2, 1), (3, 2), (4, 2), (4, 3)]:
        a = lambda seed, d=d1: Agent(G4, "alphabeta", d, "heuristic_best", seed=seed)
        b_ = lambda seed, d=d2: Agent(G4, "alphabeta", d, "heuristic_best", seed=1000 + seed)
        ax = match(G4, a, b_, N, 0); ao = match(G4, b_, a, N, 500)
        play_rows.append([f"depth {d1} vs depth {d2}", 2 * N, ax["X"] + ao["O"], ax[None] + ao[None], ax["O"] + ao["X"]])
    save_csv("e4_play_4x4.csv", ["match", "games", "first_agent_wins", "draws", "first_agent_losses"], play_rows)
    print("E4b"); [print("  ", r) for r in play_rows]
    return rows, play_rows


# ---------------------------------------------------------------- figures
def make_figures(e2, e4):
    plt.rcParams.update({"font.size": 8, "font.family": "serif"})
    # Fig 1: move ordering
    labels = ["minimax", "natural", "reverse", "random", "centre\nfirst", "heur.\nbest", "heur.\nworst"]
    lookup = {r[0]: r[1] for r in e2}
    vals = [lookup["minimax (reference)"], lookup["natural"], lookup["reverse"],
            lookup["random (mean of 20 seeds)"], lookup["center_first"],
            lookup["heuristic_best"], lookup["heuristic_worst"]]
    fig, ax = plt.subplots(figsize=(3.4, 2.2))
    bars = ax.bar(labels, vals, color=["#999"] + ["#4a7ebb"] * 6)
    ax.set_yscale("log"); ax.set_ylabel("positions examined")
    ax.tick_params(axis="x", labelsize=6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v * 1.15, f"{v:,}", ha="center", fontsize=5.5)
    ax.set_ylim(top=max(vals) * 6)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig1_move_ordering.png"), dpi=300); plt.close(fig)

    # Fig 2: nodes vs depth on 4x4 (empty board)
    rows = [r for r in e4 if r[0] == "empty board"]
    ds = [r[1] for r in rows]
    fig, ax = plt.subplots(figsize=(3.4, 2.2))
    mm = [(r[1], r[2]) for r in rows if r[2] != ""]
    ax.plot(*zip(*mm), "o-", label="Minimax")
    ax.plot(ds, [r[3] for r in rows], "s-", label="Alpha-Beta (natural)")
    ax.plot(ds, [r[4] for r in rows], "^-", label="Alpha-Beta (heuristic order)")
    ax.set_yscale("log"); ax.set_xlabel("search depth (plies)"); ax.set_ylabel("positions examined")
    ax.legend(fontsize=6); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_depth_4x4.png"), dpi=300); plt.close(fig)


if __name__ == "__main__":
    exp1_minimax_vs_alphabeta()
    e2 = exp2_move_ordering()
    exp3_depth_3x3()
    e4, _ = exp4_4x4()
    make_figures(e2, e4)
    print("done")
