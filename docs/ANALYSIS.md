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
`evaluate_heuristic_2()` in `heuristics/heuristic_2.py` combines:

- `8 * height` for each worker's current tower level.
- `3 * max(0, 4 - ManhattanDistanceFromCenter)` for each worker.
- `+1` for each legal movement destination.
- The same immediate-threat and terminal-win bonuses as Heuristic 1.
This heuristic emphasizes tower progress and central positioning, which can provide access to more areas of the board. Its weights are initial hand-designed values, not proven optimal weights.

## 3. Implementation
`game/game.py` implements the state representation, game rules, and legal-turn generation. Heuristic 1 is in `heuristics/heuristic.py`, and Heuristic 2 is in `heuristics/heuristic_2.py`. `algorithms/minimax/minimax.py` implements the shared Minimax search, while `algorithms/minimax/minimax_2.py` provides a dedicated entry point using Heuristic 2. Similarly, `algorithms/alpha_beta/alpha_beta_2.py` provides a dedicated entry point for Alpha-Beta with Heuristic 2 while reusing `algorithms/alpha_beta/alpha_beta.py`. `experiments/benchmark.py` runs experiments on the same state, and `tests/test_heuristics_search.py` checks that the heuristics differ and that the search algorithms return matching scores.

## 4. Minimax and Alpha-Beta
`minimax()` and `alpha_beta()` accept an optional evaluation function; Heuristic 1 remains the default for compatibility. Minimax with Heuristic 2 can also be run through `minimax_2()`. The benchmark runs both algorithms with each evaluation function on the same state and at the same depth.

Minimax explores the game tree without pruning. Alpha-Beta uses alpha and beta bounds to stop exploring branches that cannot improve the decision. For the same state, depth, and heuristic, the algorithms should return the same score; the selected move may differ when multiple moves tie.

## 5. Results and Discussion

### 5.1 Minimax vs Alpha-Beta Benchmark
Run `py -m experiments.benchmark` to compare Minimax and Alpha-Beta using both heuristic functions. The benchmark uses the same initial state and search depth for each comparison and records the evaluation score, expanded nodes, pruning cutoffs, elapsed time, and selected turn.

The following results were measured at depth 2 on the fixed position in `experiments/benchmark.py`:

Evaluation Function | Algorithm | Score | Nodes | Cutoffs | Time (seconds)

Heuristic 1 | Minimax | 0 | 6313 | 0 | 0.234

Heuristic 1 | Alpha-Beta | 0 | 722 | 76 | 0.059

Heuristic 2 | Minimax | 1 | 6313 | 0 | 0.307

Heuristic 2 | Alpha-Beta | 1 | 638 | 77 | 0.031
Alpha-Beta reduced the expanded nodes by approximately 88.6% with Heuristic 1 and 89.9% with Heuristic 2, while preserving the Minimax evaluation score in both cases.

These results demonstrate the efficiency of Alpha-Beta Pruning on the tested position. However, execution times may vary depending on the machine and system load.

### 5.2 AI-vs-AI Experimental Setup
To compare the playing performance of the two heuristic functions, an AI-vs-AI experiment was conducted using the shared Alpha-Beta Pruning implementation.

The experiment used the following settings:

Parameter | Value

Number of games | 20

Search algorithm | Alpha-Beta

Search depth | 2

Heuristic 1 player | AI

Heuristic 2 player | Human

Opening configurations | 4

Starting player | Alternated

Turn limit | 200
The experiment was executed using:

`py -m experiments.compare_heuristics --games 20 --depth 2`

Four predefined opening configurations were used, including two mirrored pairs that exchange the players' worker placements. Each opening was used five times, and each heuristic started ten games. Across the four openings, each opening/starting-player pairing occurred two or three times. Opening selection and AI decisions are deterministic; no randomness is used. No game reached the 200-turn limit.

The experiment recorded the winner, number of turns, nodes evaluated, decision time, and number of decisions for both heuristics. The latest run's per-game and summary data were saved in:

- `results/heuristic_comparison.csv`
- `results/heuristic_comparison_summary.csv`
- Archived timestamped run files are kept in `results/archived/`.
The terminal output, summary CSV, and recalculated per-game results agree on the total number of games, wins, draws, and average metrics.

### 5.3 Overall Statistical Summary
The latest experiment produced the following overall statistical results:

Metric | Recorded Result

Total Games | 20

Heuristic 1 Wins and Win Rate | 5 (25.0%)

Heuristic 2 Wins and Win Rate | 15 (75.0%)

Draws | 0

Average Turns | 44.25

Heuristic 1 Average Nodes per Move | 188.53

Heuristic 2 Average Nodes per Move | 237.88

Heuristic 1 Average Decision Time | 0.010460 s

Heuristic 2 Average Decision Time | 0.012603 s
Heuristic 2 won 15 out of 20 games, achieving a 75% win rate. Heuristic 1 won the remaining 5 games.

This indicates that Heuristic 2 performed better in terms of wins in this particular experiment. However, Heuristic 1 required fewer nodes and less decision time on average in the positions encountered during these matches.

### 5.4 Results by Opening Configuration
The results were also analyzed according to the opening configuration:

Opening Configuration | Heuristic 1 Wins | Heuristic 2 Wins

Opening 1 | 2 | 3

Opening 2 | 3 | 2

Opening 3 | 0 | 5

Opening 4 | 0 | 5

**Total** | **5** | **15**
Heuristic 2 won all games using Opening 3 and Opening 4, while the results were more balanced in Opening 1 and Opening 2.

The opening configurations include two pairs that exchange the players' worker placements. Therefore, the results may be affected by the initial positions as well as the heuristic evaluation functions.

### 5.5 Starting Player Analysis
The results were further grouped according to which heuristic started the game:

Starting Player | Heuristic 1 Wins | Heuristic 2 Wins

Heuristic 1 | 0 | 10

Heuristic 2 | 5 | 5

**Total** | **5** | **15**
Heuristic 2 won all ten games in which Heuristic 1 started. When Heuristic 2 started, both heuristics won five games.

This suggests that the starting player and opening configuration may influence the outcome. The current experiment does not isolate these factors sufficiently to establish a general first-player or second-player advantage.

### 5.6 Game-by-Game Results
The following table presents the recorded results for all 20 games. Execution times are in seconds and are rounded to six decimal places from the recorded CSV values.

Game | Opening | Starting Player | Depth | Winner | Turns | H1 Nodes | H2 Nodes | H1 Time (s) | H2 Time (s) | H1 Decisions | H2 Decisions

1 | opening_1 | H1 | 2 | H2 | 48 | 6146 | 6806 | 0.331125 | 0.355882 | 24 | 24

2 | opening_2 | H2 | 2 | H1 | 56 | 3638 | 5477 | 0.194885 | 0.278281 | 28 | 28

3 | opening_3 | H1 | 2 | H2 | 30 | 2953 | 4265 | 0.166274 | 0.224378 | 15 | 15

4 | opening_4 | H2 | 2 | H2 | 27 | 2702 | 3422 | 0.164529 | 0.205278 | 13 | 14

5 | opening_2 | H1 | 2 | H2 | 54 | 6081 | 6912 | 0.317158 | 0.361979 | 27 | 27

6 | opening_1 | H2 | 2 | H1 | 38 | 3091 | 4490 | 0.161927 | 0.228274 | 19 | 19

7 | opening_4 | H1 | 2 | H2 | 48 | 4696 | 6169 | 0.255555 | 0.324979 | 24 | 24

8 | opening_3 | H2 | 2 | H2 | 61 | 4451 | 5403 | 0.247909 | 0.287953 | 30 | 31

9 | opening_1 | H1 | 2 | H2 | 48 | 6146 | 6806 | 0.332095 | 0.360172 | 24 | 24

10 | opening_2 | H2 | 2 | H1 | 56 | 3638 | 5477 | 0.197313 | 0.281495 | 28 | 28

11 | opening_3 | H1 | 2 | H2 | 30 | 2953 | 4265 | 0.164548 | 0.224013 | 15 | 15

12 | opening_4 | H2 | 2 | H2 | 27 | 2702 | 3422 | 0.159594 | 0.197830 | 13 | 14

13 | opening_2 | H1 | 2 | H2 | 54 | 6081 | 6912 | 0.320844 | 0.361221 | 27 | 27

14 | opening_1 | H2 | 2 | H1 | 38 | 3091 | 4490 | 0.159031 | 0.230395 | 19 | 19

15 | opening_4 | H1 | 2 | H2 | 48 | 4696 | 6169 | 0.255526 | 0.330907 | 24 | 24

16 | opening_3 | H2 | 2 | H2 | 61 | 4451 | 5403 | 0.252417 | 0.292231 | 30 | 31

17 | opening_1 | H1 | 2 | H2 | 48 | 6146 | 6806 | 0.333741 | 0.368121 | 24 | 24

18 | opening_2 | H2 | 2 | H1 | 56 | 3638 | 5477 | 0.194384 | 0.275315 | 28 | 28

19 | opening_3 | H1 | 2 | H2 | 30 | 2953 | 4265 | 0.218082 | 0.216481 | 15 | 15

20 | opening_4 | H2 | 2 | H2 | 27 | 2702 | 3422 | 0.175603 | 0.203288 | 13 | 14

### 5.7 Discussion and Limitations
The results show a difference between the two heuristic functions:

- Heuristic 2 achieved a higher win rate in the tested matches.
- Heuristic 1 required fewer nodes and less decision time on average.
- The opening configuration and starting player may have influenced the match outcomes.
**Playing performance:** Heuristic 2 won 15 of the 20 recorded games, while Heuristic 1 won 5; there were no draws. This is a result for the tested schedule, not proof that Heuristic 2 is generally stronger. Although there are 20 game records, the deterministic schedule repeats the same opening/starting-player pairings two or three times, and the same pairings reproduce the same game path. Thus, these results cover eight distinct opening/starter combinations, not 20 independent trials.

**Search effort and timing:** Heuristic 1 averaged 188.53 explored nodes and 0.010460 seconds per decision; Heuristic 2 averaged 237.88 nodes and 0.012603 seconds per decision. These figures describe the positions each heuristic encountered. They do not isolate inherent search efficiency: different choices lead to different positions and branching factors, and elapsed time varies with system load. The AIs used the same Alpha-Beta implementation and depth, but this run alone does not establish a general computational-efficiency advantage.

**Discrepancy audit:** An earlier run's per-game CSV contained 20 game records that tallied to 5 Heuristic 1 wins, 15 Heuristic 2 wins, and no draws, while a previously reported 10–10 summary could not be verified against those rows. That earlier summary is therefore not used here. The latest run documented in this section independently reports 5–15–0 in its terminal output and summary CSV, matching a recalculation from its 20 per-game records. The decision-time values in this section are specific to the latest run.

## 6. Remaining Submission Work
This document covers the design, implementation, and experimental comparison in the listed project requirements. It does not claim to include a literature review or verified team-contribution records. Add any other course-specific requirements, and document each team member's actual contributions.