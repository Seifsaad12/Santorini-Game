"""Member 5: compare Minimax and Alpha-Beta for BOTH heuristics.

For a fair comparison each case uses the SAME board and search depth.
Use: python benchmark.py
"""

import time
from game import create_game, place_worker
from minimax import minimax
from alpha_beta import alpha_beta


def example_game():
    game = create_game()
    place_worker(game, "human", 0, 1, 1)
    place_worker(game, "human", 1, 3, 1)
    place_worker(game, "ai", 0, 1, 3)
    place_worker(game, "ai", 1, 3, 3)
    game["current_player"] = "ai"
    return game


def tactical_game():
    """An asymmetric position with potential level-3 winning threats."""
    game = example_game()
    game["board"][1][3] = 2    # AI worker on level 2
    game["board"][0][3] = 2    # A nearby level-2 tower
    game["board"][1][4] = 2    # Another level-2 tower
    game["board"][1][1] = 1    # Human worker on level 1
    return game


def run_benchmark(depth=2):
    """Measure four combinations in BOTH neutral and tactical scenarios."""
    print("Santorini benchmark | Search depth:", depth)
    print("H1 = height + mobility; H2 = height + mobility + traps + threats")
    results = {}
    for scenario_name, create_state in [("Opening", example_game),
                                        ("Tactical", tactical_game)]:
        print("\nScenario:", scenario_name)
        print("Algorithm | Heuristic | Score | Nodes | Cutoffs | Seconds | Best Turn")
        for heuristic in [1, 2]:
            for name, algorithm in [("Minimax", minimax), ("Alpha-Beta", alpha_beta)]:
                # Create an independent copy of the SAME starting board.
                game = create_state()
                start = time.perf_counter()
                result = algorithm(game, depth, heuristic=heuristic)
                elapsed = time.perf_counter() - start
                results[(scenario_name, name, heuristic)] = result
                print(name, "| H" + str(heuristic), "|", result["score"], "|",
                      result["nodes"], "|", result.get("cutoffs", 0), "|",
                      "%.4f" % elapsed, "|", result["turn"])

            # Pruning does not change the Minimax value at the same depth.
            assert (results[(scenario_name, "Minimax", heuristic)]["score"] ==
                    results[(scenario_name, "Alpha-Beta", heuristic)]["score"])

    print("\nPASS: Alpha-Beta and Minimax agree for H1 and H2 in both scenarios.")
    print("The tactical case may show different selected moves for H1 and H2.")
    print("Times vary by computer; don't compare H1 and H2 score magnitudes directly.")
    return results


if __name__ == "__main__":
    run_benchmark(depth=2)
