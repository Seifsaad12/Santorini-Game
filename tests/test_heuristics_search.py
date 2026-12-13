import unittest

from algorithms.alpha_beta.alpha_beta import alpha_beta
from algorithms.alpha_beta.alpha_beta_2 import alpha_beta_2
from algorithms.minimax.minimax import minimax
from algorithms.minimax.minimax_2 import minimax_2
from experiments.benchmark import example_game
from game.game import create_game, place_worker
from heuristics.heuristic import evaluate_heuristic_1
from heuristics.heuristic_2 import evaluate_heuristic_2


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

    def test_alpha_beta_can_search_for_human_player(self):
        game = create_game()
        place_worker(game, "human", 0, 2, 1)
        place_worker(game, "human", 1, 4, 4)
        place_worker(game, "ai", 0, 0, 0)
        place_worker(game, "ai", 1, 0, 1)
        game["board"][2][1] = 2
        game["board"][2][2] = 3
        game["current_player"] = "human"

        result = alpha_beta(
            game, 1, lambda state: 0, maximizing_player="human")

        self.assertEqual(result["turn"][1], (2, 2))
        self.assertIsNone(result["turn"][2])
        self.assertGreater(result["score"], 0)


if __name__ == "__main__":
    unittest.main()
