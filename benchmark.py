"""Member 5: Compare Minimax and Alpha-Beta on EXACTLY the same state."""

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


def run_benchmark(depth=2):
    game = example_game()
    print("Search depth:", depth)
    print("Algorithm | Score | Nodes | Time (seconds) | Best Turn")
    for name, algorithm in [("Minimax", minimax), ("Alpha-Beta", alpha_beta)]:
        start = time.perf_counter()
        result = algorithm(game, depth)
        elapsed = time.perf_counter() - start
        print(name, "|", result["score"], "|", result["nodes"],
              "|", "%.3f" % elapsed, "|", result["turn"])
    print("Note: equal scores are required; equal turns are not required in a tie.")


if __name__ == "__main__":
    run_benchmark(depth=2)
