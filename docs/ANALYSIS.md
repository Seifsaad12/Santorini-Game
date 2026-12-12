# Santorini Project Analysis

## 1. State, Actions, and State Space

The game state is represented by a dictionary containing:

- `board`: a 5x5 grid of heights from 0 to 4, where 4 represents a dome.
- `workers`: the positions of each player's two workers, stored as `(row, col)` tuples.
- `current_player`: the player whose turn it is (`human` or `ai`).
- `winner`: the winner, or `None` if the game is ongoing.

A complete action is represented as `(worker_number, move_position, build_position)`. For an immediate winning move, `build_position` is `None`. `get_legal_turns()` generates only legal complete turns, and the successor state is produced by applying a turn to a copy of the current state. The state space consists of states legally reachable from an initial state through these actions.

### State Space Size

An upper bound on the number of states is:

- Board heights: 5^25 ≈ 2.98 × 10^17 (25 cells, 5 heights each).
- Worker positions: (25 × 24 × 23 × 22) / (2! × 2!) = 75,900, treating each player's two workers as interchangeable.
- Player to move: 2.

Total: 5^25 × 75,900 × 2 ≈ 4.5 × 10^22.

This is an upper bound, not the exact number of reachable states, because it includes illegal or unreachable combinations, such as a worker standing on a dome.

## 2. Heuristic Function Designs

Both functions return a positive score when a position favors the AI and a negative score when it favors the human. Terminal wins are scored as `+100000` for the AI and `-100000` for the human.

### Heuristic 1: Height, Mobility, and Traps

`evaluate_heuristic_1()` combines:

- `+10` for a worker on level 1 and `+30` for a worker on level 2.
- `+2` for each legal movement destination.
- `-15` for a trapped worker, or `-25` if trapped at ground level.
- `+500` for an immediate AI winning threat and `-500` for an immediate human winning threat.

This heuristic emphasizes movement options, avoiding trapped workers, and progressing to higher levels.

### Heuristic 2: Tower Progress and Central Control

`evaluate_heuristic_2()` in `heuristic_2.py` combines:

- `8 * height` for each worker's current tower level.
- `3 * max(0, 4 - ManhattanDistanceFromCenter)` for each worker.
- `+1` for each legal movement destination.
- The same immediate-threat and terminal-win bonuses as Heuristic 1.

This heuristic emphasizes tower progress and central positioning, which can provide access to more areas of the board. Its weights are initial hand-designed values, not proven optimal weights.

## 3. Implementation

`game.py` implements the state representation, game rules, and legal-turn generation. Heuristic 1 is in `heuristic.py`, and Heuristic 2 is in `heuristic_2.py`. `minimax.py` implements the shared Minimax search, while `minimax_2.py` provides a dedicated entry point using Heuristic 2. Similarly, `alpha_beta_2.py` provides a dedicated entry point for Alpha-Beta with Heuristic 2 while reusing the general algorithm in `alpha_beta.py`. `benchmark.py` runs experiments on the same state, and `tests/test_heuristics_search.py` checks that the heuristics differ and that the search algorithms return matching scores.

## 4. Minimax and Alpha-Beta

`minimax()` and `alpha_beta()` accept an optional evaluation function; Heuristic 1 remains the default for compatibility. Minimax with Heuristic 2 can also be run through `minimax_2()`. The benchmark runs both algorithms with each evaluation function on the same state and at the same depth.

Minimax explores the game tree without pruning. Alpha-Beta uses alpha and beta bounds to stop exploring branches that cannot improve the decision. For the same state, depth, and heuristic, the algorithms should return the same score; the selected move may differ when multiple moves tie.

## 5. Results and Discussion

Run `py benchmark.py` to record results. For each combination, it prints the evaluation score, expanded nodes, pruning cutoffs, elapsed time, and selected turn. It also checks that Minimax and Alpha-Beta return equal scores for each heuristic at the tested depth.

For the same state and depth, Minimax and Alpha-Beta should return equal scores for each heuristic. Alpha-Beta is expected to reduce the number of expanded nodes when its bounds allow cutoffs; the reduction depends on move ordering, search depth, and the position. Results may differ between the heuristics because they assign different weights to central control, height, and mobility. One position is not enough to establish that one heuristic is generally stronger; experiments should include varied opening and midgame states and record the depth, position, and machine.

The following results were measured by running `py benchmark.py` at depth 2 on the fixed position in `benchmark.py`:

| Evaluation function | Algorithm | Score | Nodes | Cutoffs | Time (seconds) |
|---|---|---:|---:|---:|---:|
| Heuristic 1 | Minimax | 0 | 6313 | 0 | 0.234 |
| Heuristic 1 | Alpha-Beta | 0 | 722 | 76 | 0.059 |
| Heuristic 2 | Minimax | 1 | 6313 | 0 | 0.307 |
| Heuristic 2 | Alpha-Beta | 1 | 638 | 77 | 0.031 |

In this run, Alpha-Beta reduced the expanded nodes by about 88.6% with Heuristic 1 and 89.9% with Heuristic 2, while preserving the Minimax score in both cases. The evaluation score and selected move differed between the heuristics, illustrating how heuristic design affects the ranking of positions. The timings are from a single run and vary by machine and system load; rerun the benchmark on the submission machine and record those results.

## 6. Remaining Submission Work

This document covers the design, implementation, and experimental comparison in the listed project requirements. It does not claim to include a literature review or verified team-contribution records. Add any other course-specific requirements, and document each team member's actual contributions.
