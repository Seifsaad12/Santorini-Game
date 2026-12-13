"""Run AI-vs-AI Santorini games to compare the two evaluation functions."""

import argparse
import csv
import time
from datetime import datetime
from pathlib import Path

from algorithms.alpha_beta.alpha_beta import alpha_beta
from game.game import (create_game, has_legal_turn, other_player,
                       place_worker, play_turn)
from heuristics.heuristic import evaluate_heuristic_1
from heuristics.heuristic_2 import evaluate_heuristic_2


DEFAULT_RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"


PLAYER_FOR_HEURISTIC = {
    "Heuristic 1": "ai",
    "Heuristic 2": "human",
}

OPENING_CONFIGURATIONS = (
    {
        "name": "opening_1",
        "human": ((1, 1), (3, 1)),
        "ai": ((1, 3), (3, 3)),
    },
    {
        "name": "opening_2",
        "human": ((1, 3), (3, 3)),
        "ai": ((1, 1), (3, 1)),
    },
    {
        "name": "opening_3",
        "human": ((0, 0), (1, 2)),
        "ai": ((4, 4), (3, 2)),
    },
    {
        "name": "opening_4",
        "human": ((4, 4), (3, 2)),
        "ai": ((0, 0), (1, 2)),
    },
)

_OPENING_ORDERS = ((0, 1, 2, 3), (1, 0, 3, 2))

GAME_COLUMNS = [
    "game_number",
    "opening_configuration",
    "starting_player",
    "search_depth",
    "winner",
    "turns",
    "heuristic_1_nodes",
    "heuristic_2_nodes",
    "heuristic_1_time_seconds",
    "heuristic_2_time_seconds",
    "heuristic_1_decisions",
    "heuristic_2_decisions",
]

SUMMARY_COLUMNS = [
    "total_games",
    "heuristic_1_wins",
    "heuristic_2_wins",
    "draws",
    "heuristic_1_win_rate",
    "heuristic_2_win_rate",
    "average_turns",
    "heuristic_1_average_nodes_per_move",
    "heuristic_2_average_nodes_per_move",
    "heuristic_1_average_decision_time_seconds",
    "heuristic_2_average_decision_time_seconds",
]


def create_experiment_game(starting_player, opening_configuration):
    """Create a game from one of the predefined valid openings."""
    if starting_player not in ("human", "ai"):
        raise ValueError("starting_player must be 'human' or 'ai'")
    game = create_game()
    for player in ("human", "ai"):
        for worker, (row, col) in enumerate(opening_configuration[player]):
            if not place_worker(game, player, worker, row, col):
                raise RuntimeError(
                    "Invalid worker placement in " +
                    opening_configuration["name"])
    game["current_player"] = starting_player
    return game


def schedule_games(num_games, opening_offset=0):
    """Balance openings and alternate starters in a repeatable schedule."""
    if num_games < 1:
        raise ValueError("num_games must be at least 1")
    if opening_offset not in range(len(OPENING_CONFIGURATIONS)):
        raise ValueError("opening_offset must be between 0 and 3")

    scheduled_games = []
    for game_index in range(num_games):
        block, position = divmod(game_index, len(OPENING_CONFIGURATIONS))
        ordered_index = _OPENING_ORDERS[block % len(_OPENING_ORDERS)][position]
        opening_index = (
            ordered_index + opening_offset) % len(OPENING_CONFIGURATIONS)
        scheduled_games.append({
            "game_number": game_index + 1,
            "opening_configuration": OPENING_CONFIGURATIONS[opening_index],
            "starting_player": "ai" if game_index % 2 == 0 else "human",
        })
    return scheduled_games


def create_output_paths(output_dir=".", timestamp=None):
    """Return unique per-run CSV paths without replacing earlier results."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if timestamp is None:
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")

    suffix = ""
    collision = 0
    while True:
        if collision:
            suffix = "_{:02d}".format(collision)
        results_path = output_dir / (
            "heuristic_comparison_{}{}.csv".format(timestamp, suffix))
        summary_path = output_dir / (
            "heuristic_comparison_summary_{}{}.csv".format(timestamp, suffix))
        if not results_path.exists() and not summary_path.exists():
            return results_path, summary_path
        collision += 1


def _evaluator_for_player(evaluator, player):
    """Adapt the fixed ai-minus-human heuristics to either player's view."""
    if player == "ai":
        return evaluator
    return lambda game: -evaluator(game)


def play_game(game_number, depth, max_turns, opening_configuration,
              starting_player):
    game = create_experiment_game(starting_player, opening_configuration)
    stats = {
        "Heuristic 1": {"nodes": 0, "time": 0.0, "decisions": 0},
        "Heuristic 2": {"nodes": 0, "time": 0.0, "decisions": 0},
    }

    while game["winner"] is None and stats["Heuristic 1"]["decisions"] + \
            stats["Heuristic 2"]["decisions"] < max_turns:
        player = game["current_player"]
        if not has_legal_turn(game, player):
            game["winner"] = other_player(player)
            break

        heuristic_name = next(
            name for name, assigned_player in PLAYER_FOR_HEURISTIC.items()
            if assigned_player == player)
        evaluator = (evaluate_heuristic_1 if heuristic_name == "Heuristic 1"
                     else evaluate_heuristic_2)

        started = time.perf_counter()
        result = alpha_beta(
            game,
            depth,
            _evaluator_for_player(evaluator, player),
            maximizing_player=player,
        )
        stats[heuristic_name]["time"] += time.perf_counter() - started
        stats[heuristic_name]["nodes"] += result["nodes"]
        stats[heuristic_name]["decisions"] += 1

        turn = result["turn"]
        if turn is None:
            raise RuntimeError(
                "Alpha-Beta returned no turn despite a legal turn being available")
        worker, destination, build_position = turn
        arguments = (player, worker, destination[0], destination[1])
        if build_position is not None:
            arguments += (build_position[0], build_position[1])
        if not play_turn(game, *arguments):
            raise RuntimeError("Alpha-Beta generated an illegal turn")

    winner = game["winner"]
    if winner is None:
        winner_label = "Draw"
    else:
        winner_label = next(
            name for name, assigned_player in PLAYER_FOR_HEURISTIC.items()
            if assigned_player == winner)

    return {
        "game_number": game_number,
        "opening_configuration": opening_configuration["name"],
        "starting_player": next(
            name for name, assigned_player in PLAYER_FOR_HEURISTIC.items()
            if assigned_player == starting_player),
        "search_depth": depth,
        "winner": winner_label,
        "turns": stats["Heuristic 1"]["decisions"] +
                 stats["Heuristic 2"]["decisions"],
        "heuristic_1_nodes": stats["Heuristic 1"]["nodes"],
        "heuristic_2_nodes": stats["Heuristic 2"]["nodes"],
        "heuristic_1_time_seconds": stats["Heuristic 1"]["time"],
        "heuristic_2_time_seconds": stats["Heuristic 2"]["time"],
        "heuristic_1_decisions": stats["Heuristic 1"]["decisions"],
        "heuristic_2_decisions": stats["Heuristic 2"]["decisions"],
    }


def _average(total, count):
    return total / count if count else 0.0


def summarize(results):
    total_games = len(results)
    wins_1 = sum(row["winner"] == "Heuristic 1" for row in results)
    wins_2 = sum(row["winner"] == "Heuristic 2" for row in results)
    draws = sum(row["winner"] == "Draw" for row in results)
    decisions_1 = sum(row["heuristic_1_decisions"] for row in results)
    decisions_2 = sum(row["heuristic_2_decisions"] for row in results)
    nodes_1 = sum(row["heuristic_1_nodes"] for row in results)
    nodes_2 = sum(row["heuristic_2_nodes"] for row in results)
    time_1 = sum(row["heuristic_1_time_seconds"] for row in results)
    time_2 = sum(row["heuristic_2_time_seconds"] for row in results)

    return {
        "total_games": total_games,
        "heuristic_1_wins": wins_1,
        "heuristic_2_wins": wins_2,
        "draws": draws,
        "heuristic_1_win_rate": _average(wins_1, total_games),
        "heuristic_2_win_rate": _average(wins_2, total_games),
        "average_turns": _average(sum(row["turns"] for row in results),
                                  total_games),
        "heuristic_1_average_nodes_per_move": _average(nodes_1, decisions_1),
        "heuristic_2_average_nodes_per_move": _average(nodes_2, decisions_2),
        "heuristic_1_average_decision_time_seconds": _average(
            time_1, decisions_1),
        "heuristic_2_average_decision_time_seconds": _average(
            time_2, decisions_2),
    }


def _write_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def run_experiment(num_games=20, depth=2, max_turns=200, opening_offset=0,
                   output_dir=DEFAULT_RESULTS_DIR):
    if num_games < 1:
        raise ValueError("num_games must be at least 1")
    if depth < 1:
        raise ValueError("depth must be at least 1")
    if max_turns < 1:
        raise ValueError("max_turns must be at least 1")
    if opening_offset not in range(len(OPENING_CONFIGURATIONS)):
        raise ValueError("opening_offset must be between 0 and 3")

    results = [
        play_game(
            scheduled["game_number"],
            depth,
            max_turns,
            scheduled["opening_configuration"],
            scheduled["starting_player"],
        )
        for scheduled in schedule_games(num_games, opening_offset)
    ]
    summary = summarize(results)
    output_dir = Path(output_dir)
    results_path, summary_path = create_output_paths(
        output_dir / "archived")
    _write_csv(results_path, GAME_COLUMNS, results)
    _write_csv(summary_path, SUMMARY_COLUMNS, [summary])
    latest_results_path = output_dir / "heuristic_comparison.csv"
    latest_summary_path = output_dir / "heuristic_comparison_summary.csv"
    _write_csv(latest_results_path, GAME_COLUMNS, results)
    _write_csv(latest_summary_path, SUMMARY_COLUMNS, [summary])
    print_summary(summary)
    print("Results CSV:", latest_results_path.resolve())
    print("Summary CSV:", latest_summary_path.resolve())
    print("Archived run CSV:", results_path.resolve())
    print("Archived summary CSV:", summary_path.resolve())
    return results, summary, latest_results_path, latest_summary_path


def print_summary(summary):
    print("Heuristic comparison")
    print("Games:", summary["total_games"])
    print("Heuristic 1 wins:", summary["heuristic_1_wins"])
    print("Heuristic 2 wins:", summary["heuristic_2_wins"])
    print("Draws:", summary["draws"])
    print("Heuristic 1 win rate: {:.1%}".format(
        summary["heuristic_1_win_rate"]))
    print("Heuristic 2 win rate: {:.1%}".format(
        summary["heuristic_2_win_rate"]))
    print("Average turns: {:.2f}".format(summary["average_turns"]))
    print("Heuristic 1 average nodes per move: {:.2f}".format(
        summary["heuristic_1_average_nodes_per_move"]))
    print("Heuristic 2 average nodes per move: {:.2f}".format(
        summary["heuristic_2_average_nodes_per_move"]))
    print("Heuristic 1 average decision time: {:.6f}s".format(
        summary["heuristic_1_average_decision_time_seconds"]))
    print("Heuristic 2 average decision time: {:.6f}s".format(
        summary["heuristic_2_average_decision_time_seconds"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=20,
                        help="number of games to play (default: 20)")
    parser.add_argument("--depth", type=int, default=2,
                        help="Alpha-Beta search depth (default: 2)")
    parser.add_argument("--max-turns", type=int, default=200,
                        help="maximum total moves per game (default: 200)")
    parser.add_argument(
        "--opening-offset", type=int, choices=range(4), default=0,
        help="rotate the deterministic opening schedule by 0-3 positions")
    parser.add_argument(
        "--output-dir", default=str(DEFAULT_RESULTS_DIR),
        help="directory for current and archived CSV outputs")
    arguments = parser.parse_args()
    try:
        run_experiment(arguments.games, arguments.depth,
                       arguments.max_turns, arguments.opening_offset,
                       arguments.output_dir)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
