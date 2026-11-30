# Minesweeper with an AI solver

A desktop Minesweeper game in Python using PySide6, with a built-in AI that finds safe moves through logical deduction and, in advanced mode, calculates the probability that each hidden tile is a mine.

![Expert game with the probability map turned on](./docs/images/probability-map.png)

## Features

- Four difficulties, each with an adjustable number of mines:

  | Difficulty   | Board   | Mines (default) | Mines (range) |
  | ------------ | ------- | --------------- | ------------- |
  | Beginner     | 9 × 9   | 10              | 5–20          |
  | Intermediate | 16 × 16 | 40              | 30–60         |
  | Advanced     | 20 × 20 | 70              | 50–100        |
  | Expert       | 16 × 30 | 99              | 80–150        |

- The first click and its neighbours are always safe, so every game starts with an open area.
- Leaderboard with the top 10 scores per difficulty, saved as JSON. The score rewards more mines and a faster time: `mines² / seconds × 100`.
- **AI Safe Move** reveals a tile the AI has proven to be safe.
- **AI Flag Mine** flags a tile the AI has proven to be a mine.
- **Advanced AI** (turned on in the menu) adds a probability map that shows each hidden tile's chance of being a mine.

## How the AI works

### Logic solver

Every revealed number becomes a constraint: "these hidden neighbours contain exactly N mines". The solver keeps a list of these constraints and repeatedly applies two rules:

- If a constraint has 0 mines, all its tiles are safe. If its mine count equals its number of tiles, all of them are mines.
- If one constraint's tiles are a subset of another's, subtracting them gives a new constraint (for example, `{A, B, C} = 2` and `{A, B} = 1` give `{C} = 1`).

The knowledge-base approach is based on [Harvard's CS50 AI](https://cs50.harvard.edu/ai/) Minesweeper project.

### Probability solver

When logic alone can't find a safe move, the advanced AI estimates probabilities:

1. **Frontier.** It collects the hidden tiles that border revealed numbers and aren't already known to be safe or mines.
2. **Backtracking.** It tries every mine/safe assignment of the frontier tiles and prunes as soon as an assignment breaks a constraint.
3. **Weighting.** Each valid assignment is weighted by the number of ways the remaining mines can be placed on the other hidden tiles (`math.comb`). Assignments that leave more room for the rest of the mines are more likely.
4. **Result.** A tile's probability is the weighted share of valid assignments where it's a mine. Tiles away from the frontier share one average probability.

The calculation runs in a separate `QThread`, so the UI stays responsive. A new click cancels a calculation that is still running.

## Running it

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Run the tests with `pytest`.

## Project structure

```
core/    game logic: board, tiles, leaderboard, AI solvers
ui/      PySide6 views: main window, menu, game, styles
tests/   pytest tests
main.py  entry point
```
