"""Member 6: A complete playable text interface (no external libraries)."""

import time

from algorithms.alpha_beta.alpha_beta import alpha_beta
from algorithms.minimax.minimax import minimax
from game.game import (create_game, get_legal_turns, place_worker,
                       play_turn, show_board)


def read_position(message):
    """Read 'row col' and return a tuple, or None if the input is invalid."""
    answer = input(message).strip().split()
    if len(answer) != 2:
        return None
    try:
        return (int(answer[0]), int(answer[1]))
    except ValueError:
        return None


def setup_game(game):
    print("\nPlace your two workers on the 5x5 board (row col, from 0 to 4).")
    for worker_number in range(2):
        while True:
            show_board(game)
            position = read_position("Place H" + str(worker_number + 1) + ": ")
            if position is not None and place_worker(game, "human", worker_number,
                                                       position[0], position[1]):
                break
            print("Invalid placement. Try again.")

    # Deterministic, beginner-friendly AI starting positions.
    preferred = [(1, 3), (3, 1), (3, 3), (1, 1), (0, 4), (4, 0)]
    for worker_number in range(2):
        for row, col in preferred:
            if place_worker(game, "ai", worker_number, row, col):
                break

    print("\nBoth players have placed their workers.")
    show_board(game)


def human_turn(game):
    turns = get_legal_turns(game, "human")
    if not turns:
        game["winner"] = "ai"
        return

    while True:
        print("\nYour turn. Choose worker 1 or 2 (or Q to quit).")
        answer = input("Worker: ").strip().lower()
        if answer == "q":
            return "quit"
        if answer not in ["1", "2"]:
            print("Choose 1 or 2.")
            continue
        worker_number = int(answer) - 1
        worker_turns = [turn for turn in turns if turn[0] == worker_number]
        destinations = sorted(set(turn[1] for turn in worker_turns))
        if not destinations:
            print("This worker has no complete legal turn. Choose the other worker.")
            continue

        print("Legal destinations:", destinations)
        destination = read_position("Move to (row col): ")
        if destination not in destinations:
            print("Illegal destination. Try again.")
            continue

        matching_turns = [turn for turn in worker_turns if turn[1] == destination]
        winning_turn = [turn for turn in matching_turns if turn[2] is None]
        if winning_turn:
            play_turn(game, "human", worker_number, destination[0], destination[1])
            return

        build_positions = sorted(set(turn[2] for turn in matching_turns))
        print("Legal build positions:", build_positions)
        build_position = read_position("Build at (row col): ")
        if build_position not in build_positions:
            print("Illegal build position. Try again.")
            continue

        success = play_turn(game, "human", worker_number,
                            destination[0], destination[1],
                            build_position[0], build_position[1])
        if success:
            return
        print("The full turn was rejected. Try again.")


def ai_turn(game, algorithm, depth):
    print("\nAI is choosing a move...")
    start = time.perf_counter()
    if algorithm == "minimax":
        result = minimax(game, depth)
    else:
        result = alpha_beta(game, depth)
    elapsed = time.perf_counter() - start

    turn = result["turn"]
    if turn is None:
        game["winner"] = "human"
        return
    worker_number, destination, build_position = turn
    if build_position is None:
        success = play_turn(game, "ai", worker_number,
                            destination[0], destination[1])
    else:
        success = play_turn(game, "ai", worker_number,
                            destination[0], destination[1],
                            build_position[0], build_position[1])
    if not success:
        raise RuntimeError("AI generated an illegal turn")

    print("AI moved A" + str(worker_number + 1), "to", destination,
          "and built at", build_position)
    print("Algorithm:", algorithm, "| Depth:", depth,
          "| Score:", result["score"],
          "| Nodes:", result["nodes"],
          "| Time: %.3fs" % elapsed)
    if "cutoffs" in result:
        print("Alpha-Beta cutoffs:", result["cutoffs"])


def main():
    print("\n===== SANTORINI: HUMAN VS AI =====")
    print("5x5 board | two workers each | move, then build | reach level 3 to win")
    algorithm = input("Algorithm [alpha/minimax] (default: alpha): ").strip().lower()
    if algorithm not in ["alpha", "minimax"]:
        algorithm = "alpha"
    depth_input = input("Search depth [1/2/3] (default: 2): ").strip()
    depth = int(depth_input) if depth_input in ["1", "2", "3"] else 2
    if algorithm == "minimax" and depth == 3:
        print("Warning: depth 3 Minimax may take a long time. Try alpha-beta.")

    game = create_game()
    setup_game(game)
    while game["winner"] is None:
        print("\n--------------------------------")
        show_board(game)
        if game["current_player"] == "human":
            if human_turn(game) == "quit":
                print("Game ended by user.")
                return
        else:
            ai_turn(game, algorithm, depth)

    show_board(game)
    if game["winner"] == "human":
        print("\nCongratulations! Human wins.")
    else:
        print("\nAI wins.")


if __name__ == "__main__":
    main()
