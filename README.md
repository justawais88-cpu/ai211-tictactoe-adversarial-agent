# Unbeatable Tic-Tac-Toe: Minimax, Alpha-Beta Pruning and Move Ordering

AI-211 (Artificial Intelligence and Machine Learning), Fall 2026, GIK Institute  
Course project, **AI track: adversarial game-playing agent**

Group No.: 14  |  Members: M.Awais Sharif(2025415) , Hassan Ayaz Afridi(2025287)

## What this project does

A game-playing agent for Tic-Tac-Toe (3x3, and a 4x4 four-in-a-row variant) written from
scratch using only methods from the AI-211 outline (AIMA Chapter 6):

* **Minimax** and **Alpha-Beta pruning**, verified to return identical values
* **Move ordering** study (natural, reverse, random, centre-first, heuristic best/worst-first)
* **Depth-limited search** with a hand-made **evaluation function**
* A terminal game so you can play against the agent

The full write-up is in `report.pdf`.

## Project layout

```
src/game.py         rules, board, utility (n x n board, k in a row)
src/evaluation.py   heuristic evaluation function
src/ordering.py     move-ordering strategies
src/search.py       minimax, alphabeta, choose\\\\\\\\\\\\\\\_move
src/agents.py       Agent / RandomPlayer / HumanPlayer, play\\\\\\\\\\\\\\\_game
play.py             play against the agent in the terminal
experiments.py      reproduces every table and figure in the report
tests/              unit tests (9 tests)
results/            CSV files and figures produced by experiments.py
report.pdf          final report (IEEE format)
```

## Setup

Python 3.9 or newer. The only dependency is Matplotlib (used for the figures).

```
pip install -r requirements.txt
```

No dataset is needed: the game rules generate all positions.

## Run

```
python play.py                       # you (O) vs the agent (X), 3x3
python play.py --human-first         # you play X
python play.py --n 4 --depth 4       # 4x4 board, depth-limited agent
python -m unittest discover -s tests -v    # 9 tests, about 30 s
python experiments.py                # all experiments, about 3.5 min
```

All random choices use fixed seeds, so results are repeatable.

## Key results (3x3, full depth)

||Positions examined (empty board)|
|-|-|
|Minimax|549,946|
|Alpha-Beta, natural order|20,866|
|Alpha-Beta, heuristic best-first order|1,940|

Alpha-Beta gave the same value as Minimax on all 4,520 reachable non-terminal positions.
"Positions examined" counts calls to the search function (hardware independent).

## References

* S. Russell and P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., ch. 6.

## AI use disclosure

Claude was used to help in deriving most of the data used in this report from our source code and assisted us in the README file as well. It was also used to guide us on which separate files should be made for an organized look of the project.

