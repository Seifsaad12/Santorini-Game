"""Member 5: Compare Minimax and Alpha-Beta on EXACTLY the same state."""

import time
from algorithms.alpha_beta.alpha_beta import alpha_beta
from algorithms.minimax.minimax import minimax
from game.game import create_game, place_worker
from heuristics.heuristic import evaluate_heuristic_1
from heuristics.heuristic_2 import evaluate_heuristic_2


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
    print("Heuristic | Algorithm | Score | Nodes | Cutoffs | Time (seconds) | Best Turn")
    for heuristic_name, evaluator in [
            ("Heuristic 1", evaluate_heuristic_1),
            ("Heuristic 2", evaluate_heuristic_2)]:
        results = {}
        for name, algorithm in [("Minimax", minimax), ("Alpha-Beta", alpha_beta)]:
            start = time.perf_counter()
            result = algorithm(game, depth, evaluator)
            elapsed = time.perf_counter() - start
            results[name] = result
            print(heuristic_name, "|", name, "|", result["score"], "|",
                  result["nodes"], "|", result.get("cutoffs", 0), "|",
                  "%.3f" % elapsed, "|", result["turn"])

        if results["Minimax"]["score"] != results["Alpha-Beta"]["score"]:
            raise AssertionError(
                "Minimax and Alpha-Beta scores differ for " + heuristic_name)

    print("Equal scores are required for each heuristic; tied best turns may differ.")


if __name__ == "__main__":
    run_benchmark(depth=2)
