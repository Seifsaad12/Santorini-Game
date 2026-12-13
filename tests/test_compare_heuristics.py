import tempfile
import unittest
from collections import Counter
from pathlib import Path

from experiments.compare_heuristics import (
    OPENING_CONFIGURATIONS,
    create_experiment_game,
    create_output_paths,
    schedule_games,
)
from game.game import setup_complete


class HeuristicComparisonTests(unittest.TestCase):
    def test_openings_are_valid_mirrored_pairs(self):
        self.assertEqual(OPENING_CONFIGURATIONS[0]["human"],
                         OPENING_CONFIGURATIONS[1]["ai"])
        self.assertEqual(OPENING_CONFIGURATIONS[0]["ai"],
                         OPENING_CONFIGURATIONS[1]["human"])
        self.assertEqual(OPENING_CONFIGURATIONS[2]["human"],
                         OPENING_CONFIGURATIONS[3]["ai"])
        self.assertEqual(OPENING_CONFIGURATIONS[2]["ai"],
                         OPENING_CONFIGURATIONS[3]["human"])

        for opening in OPENING_CONFIGURATIONS:
            game = create_experiment_game("ai", opening)
            self.assertTrue(setup_complete(game))
            self.assertEqual(len({
                position
                for positions in game["workers"].values()
                for position in positions
            }), 4)

    def test_schedule_balances_openings_and_independently_alternates_starts(self):
        schedule = schedule_games(8)
        opening_counts = Counter(
            game["opening_configuration"]["name"] for game in schedule)
        self.assertEqual(set(opening_counts.values()), {2})
        self.assertEqual(
            [game["starting_player"] for game in schedule],
            ["ai", "human"] * 4)

        for opening in OPENING_CONFIGURATIONS:
            starters = {
                game["starting_player"] for game in schedule
                if game["opening_configuration"]["name"] == opening["name"]
            }
            self.assertEqual(starters, {"ai", "human"})

    def test_partial_schedule_distributes_games_with_at_most_one_difference(self):
        schedule = schedule_games(6)
        counts = Counter(
            game["opening_configuration"]["name"] for game in schedule)
        self.assertLessEqual(max(counts.values()) - min(counts.values()), 1)
        self.assertEqual(
            Counter(game["starting_player"] for game in schedule),
            {"ai": 3, "human": 3})

    def test_output_paths_are_timestamped_and_never_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            results_directory = Path(directory) / "results"
            first_results, first_summary = create_output_paths(
                results_directory, "2026-12-13_153000")
            first_results.touch()
            second_results, second_summary = create_output_paths(
                results_directory, "2026-12-13_153000")

            self.assertTrue(results_directory.is_dir())
            self.assertEqual(first_results.name,
                             "heuristic_comparison_2026-12-13_153000.csv")
            self.assertEqual(
                first_summary.name,
                "heuristic_comparison_summary_2026-12-13_153000.csv")
            self.assertNotEqual(first_results, second_results)
            self.assertNotEqual(first_summary, second_summary)


if __name__ == "__main__":
    unittest.main()
