# Intelligent Santorini - Student Study Version

**Artificial Intelligence (AI310 / CS361) - Project 6**

A playable **5x5 Santorini** game with **Human vs AI**, written in beginner-friendly Python using **lists, dictionaries, functions, loops, and recursion**. It includes **Minimax, Alpha-Beta Pruning, and two spatial heuristics**. No `@dataclass`, complex type hints, or third-party libraries are required.

> **Purpose:** A working reference implementation for a student team to run, understand, test, improve, and defend. The team must verify the code and document its own actual contributions before submission. The project instructions require every member to contribute across the phases.

## Quick start (Windows / VS Code)

1. Extract the ZIP to a normal folder and open that folder in VS Code.
2. Open **Terminal > New Terminal**.
3. Run the **graphical game**:

   ```powershell
   py -m game.gui
   ```

   Or use the **text version** (always available, even without tkinter):

   ```powershell
   py -m game.main
   ```

   On some computers replace `py` with `python`.

4. Run all tests:

   ```powershell
   py -m unittest discover -s tests -v
   ```

5. Compare both AI algorithms:

   ```powershell
   py -m experiments.benchmark
   ```

6. Run the AI-vs-AI heuristic comparison:

   ```powershell
   py -m experiments.compare_heuristics --games 20 --depth 2
   ```

   The latest data is saved in `results/heuristic_comparison.csv` and
   `results/heuristic_comparison_summary.csv`. Timestamped run records are
   retained in `results/archived/`.

**Requirements:** Python 3.9+; standard library only. `tkinter` is normally included with Python installers on Windows and is used only by `game/gui.py`. The text game and AI need no GUI libraries.

## How to play

- The board has **5 rows and 5 columns**, indexed `0..4`.
- Each player has **two workers**.
- Place H1 and H2 at the beginning. The computer places A1 and A2 on free cells.
- On a normal turn, **move one worker to one of its 8 neighboring cells**, then **build one level on a free neighboring cell**.
- A worker may move to a cell of **at most one level higher** than its current cell (moving down any number of levels is allowed).
- Heights: **0** = ground, **1/2/3** = building levels, **4** = dome. No worker may move to or build on a dome.
- A worker wins **immediately** when it moves **from level 2 up to level 3**. That winning turn has no build action.
- If the player who must play has **no legal complete turn**, that player loses.
- No god powers or optional expansion rules are implemented. This follows the basic movement/building rules specified by the course assignment.

## Project structure

```text
Santorini-Game/
├── game/
│   ├── __init__.py
│   ├── game.py
│   ├── gui.py
│   └── main.py
├── algorithms/
│   ├── __init__.py
│   ├── minimax/
│   │   ├── __init__.py
│   │   ├── minimax.py
│   │   └── minimax_2.py
│   └── alpha_beta/
│       ├── __init__.py
│       ├── alpha_beta.py
│       └── alpha_beta_2.py
├── heuristics/
│   ├── __init__.py
│   ├── heuristic.py
│   └── heuristic_2.py
├── experiments/
│   ├── __init__.py
│   ├── benchmark.py
│   └── compare_heuristics.py
├── results/
│   ├── heuristic_comparison.csv
│   ├── heuristic_comparison_summary.csv
│   └── archived/
│       ├── heuristic_comparison_<timestamp>.csv
│       └── heuristic_comparison_summary_<timestamp>.csv
├── docs/
│   └── ANALYSIS.md
├── tests/
│   ├── test_compare_heuristics.py
│   └── test_heuristics_search.py
├── README.md
└── requirements.txt
```

Read [docs/ANALYSIS.md](docs/ANALYSIS.md) before preparing the final report.

### Existing ownership map

| Files | Focus | Main owner |
|---|---|---|
| `game/game.py` (state and display) | Board/state, worker placement, display, `copy_game` | Member 1 |
| `game/game.py` (rules) | Movement, building, legal turns, win/turn validation | Member 2 |
| `heuristics/` | Spatial heuristics, threats, and mobility | Member 3 |
| `algorithms/minimax/` | Fixed-depth Minimax search | Member 4 |
| `algorithms/alpha_beta/`, `experiments/benchmark.py` | Alpha-Beta pruning and measurements | Member 5 |
| `game/main.py`, `game/gui.py` | Human-vs-AI interaction and integration | Member 6 |
| `tests/`, `docs/` | Regression tests and analysis | All members |

## Core architecture

- **Game state** is a dictionary containing `board`, `workers`, `current_player`, and `winner`.
- **Board** is a 5x5 list of lists holding heights `0..4`.
- **Worker positions** are stored separately as two lists of `(row, col)` tuples.
- **Complete turn** is a tuple:

  ```python
  (worker_number, (move_row, move_col), (build_row, build_col))
  ```

  For an immediate win, `build_position` is `None`:

  ```python
  (worker_number, (move_row, move_col), None)
  ```

- `get_legal_turns()` generates only legal **complete turns**, so ordinary moves without a possible build are excluded.
- `copy_game()` copies board rows and worker lists before a simulated AI move. Search never mutates the live board.
- `evaluate_heuristic_1()` in `heuristics/heuristic.py` and `evaluate_heuristic_2()` in `heuristics/heuristic_2.py` return positive scores when a position favors **AI**, negative scores when favoring **human**. The shared `minimax()` also accepts an evaluator; its default remains Heuristic 1.
- `minimax()` searches without pruning; use `minimax_2()` from `algorithms/minimax/minimax_2.py` for Minimax with Heuristic 2. `alpha_beta()` searches with cutoffs; use `alpha_beta_2()` from `algorithms/alpha_beta/alpha_beta_2.py` for Alpha-Beta with Heuristic 2. The benchmark compares both algorithms under both heuristics.

## Why the code matches the course

- **Lecture 3**: State-space representation, actions, successor states, backtracking.
- **Lecture 5**: Search strategies, depth limits, heuristic functions.
- **Lecture 6**: Two-player adversarial search, fixed-ply Minimax, Alpha-Beta Pruning.
- **Practical sections**: Python lists and dictionaries, functions, loops, recursion, and backtracking.

This implementation doesn't require Genetic Algorithms, Decision Trees/ID3, Perceptrons, Ensemble Learning or datasets for training because Santorini is a **search-based** game, not a learned classifier.

## Heuristic designs

Both evaluators use `score = position_score(ai) - position_score(human) + threat_bonus`.

### Heuristic 1: height, mobility, and traps

The team should understand the weights, run experiments, and justify any changes:

- Worker at level 1: `+10`; worker at level 2: `+30`.
- Each available movement destination: `+2`.
- Trapped worker: `-15`; trapped on ground: `-25`.
- Immediate level-3 win threat: `+500` for AI, `-500` for human.
- Finished game: `+100000` for AI victory or `-100000` for human victory. Search also prefers faster wins by adjusting terminal score using depth from root.

These are initial hand-designed weights, not learned from a dataset. They are candidates for experimentation, not universal optimal values.

### Heuristic 2: tower progress and central control

- Each worker's current tower level contributes `8 * height`.
- Proximity to the board center contributes `3 * max(0, 4 - ManhattanDistanceFromCenter)`.
- Each legal movement destination contributes `+1`.
- Immediate level-3 win threats contribute `+500` for AI or `-500` for human, as in Heuristic 1.
- Terminal wins are scored as `+100000` for AI and `-100000` for human.

This evaluator emphasizes strategic central access and tower progress rather than Heuristic 1's larger mobility reward and trapped-worker penalties. Both are hand-designed starting points.

## Benchmark

Run `py -m experiments.benchmark` to compare Minimax and Alpha-Beta with each heuristic on the same fixed state. The benchmark prints scores, expanded nodes, pruning cutoffs, elapsed time, and selected turns; it also checks that the two algorithms return the same score for each heuristic. At search **depth 2**, an earlier run using Heuristic 1 gave:

On the fixed example in `experiments/benchmark.py`, at search **depth 2**, one test run gave:

| Algorithm | Evaluation score | Expanded nodes | Time (example only) |
|---|---:|---:|---:|
| Minimax | 0 | 6,313 | ~0.13 seconds |
| Alpha-Beta | 0 | 722 | ~0.02 seconds |

This illustrates how pruning can reduce the nodes evaluated while preserving the Minimax score for that state and depth. Times vary by laptop. Run the updated benchmark for both heuristics and record your actual numbers in the report.

**Depth** counts complete turns (move + build). Start at depth **2**; depth **3** is optional and may be slower in crowded/midgame positions. Plain Minimax at depth 3 is especially expensive.

## Important distinction: low-level helpers vs a full turn

`move_worker()` and `build()` are basic educational helper functions to match the first lessons. They do **not** enforce which action comes first. The actual interactive game and AI use `play_turn()` and `apply_turn()` (for already-validated search actions), so an entire legal move/build turn is checked together before changing the game.

## What the team still needs to prepare

The implementation and a report draft are included. Run the benchmark and record the actual results, then add any course-specific diagrams, verified literature review, and each member's true contribution required by the instructor. See [docs/ANALYSIS.md](docs/ANALYSIS.md).
