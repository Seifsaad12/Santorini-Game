import unittest

from alpha_beta import alpha_beta
from alpha_beta_2 import alpha_beta_2
from benchmark import example_game
from game import create_game, place_worker
from heuristic import evaluate_heuristic_1
from heuristic_2 import evaluate_heuristic_2
from minimax import minimax
from minimax_2 import minimax_2


class HeuristicSearchTests(unittest.TestCase):
    def test_heuristics_score_centrality_differently(self):
        game = create_game()
        place_worker(game, "human", 0, 0, 0)
        place_worker(game, "human", 1, 0, 1)
        place_worker(game, "ai", 0, 2, 2)
        place_worker(game, "ai", 1, 2, 3)

        self.assertNotEqual(
            evaluate_heuristic_1(game),
            evaluate_heuristic_2(game))

    def test_alpha_beta_matches_minimax_for_both_heuristics(self):
        game = example_game()
        for evaluator in (evaluate_heuristic_1, evaluate_heuristic_2):
            with self.subTest(evaluator=evaluator.__name__):
                minimax_result = minimax(game, 1, evaluator)
                alpha_beta_result = alpha_beta(game, 1, evaluator)
                self.assertEqual(
                    minimax_result["score"],
                    alpha_beta_result["score"])

    def test_minimax_2_uses_heuristic_2(self):
        game = example_game()
        dedicated_result = minimax_2(game, 1)
        configured_result = minimax(game, 1, evaluate_heuristic_2)
        self.assertEqual(dedicated_result, configured_result)

    def test_alpha_beta_2_matches_minimax_2(self):
        game = example_game()
        minimax_result = minimax_2(game, 1)
        alpha_beta_result = alpha_beta_2(game, 1)
        self.assertEqual(minimax_result["score"], alpha_beta_result["score"])


if __name__ == "__main__":
    unittest.main()
