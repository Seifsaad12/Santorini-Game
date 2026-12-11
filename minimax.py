"""Member 4: Fixed-depth Minimax (Lecture 6), without pruning."""

from game import apply_turn, copy_game, get_legal_turns, has_legal_turn
from heuristic import WIN_SCORE, evaluate


def minimax(game, depth=2, heuristic=2):
    """Return a dictionary with the best turn, its score and explored nodes."""
    if depth < 1:
        raise ValueError("depth must be at least 1")
    if heuristic not in [1, 2]:
        raise ValueError("heuristic must be 1 or 2")
    statistics = {"nodes": 0}
    score, turn = search(game, depth, statistics, 0, heuristic)
    return {"turn": turn, "score": score, "nodes": statistics["nodes"]}


def search(game, depth, statistics, ply, heuristic=2):
    statistics["nodes"] += 1

    if game["winner"] is not None:
        if game["winner"] == "ai":
            return WIN_SCORE - ply, None
        return -WIN_SCORE + ply, None

    # A player unable to take a complete turn loses.
    if depth == 0:
        if not has_legal_turn(game, game["current_player"]):
            if game["current_player"] == "ai":
                return -WIN_SCORE + ply, None
            return WIN_SCORE - ply, None
        return evaluate(game, heuristic), None

    turns = get_legal_turns(game)
    if not turns:
        if game["current_player"] == "ai":
            return -WIN_SCORE + ply, None
        return WIN_SCORE - ply, None

    maximizing = game["current_player"] == "ai"
    best_score = -float("inf") if maximizing else float("inf")
    best_turn = None

    for turn in turns:
        child = copy_game(game)
        apply_turn(child, turn)
        score, ignored_turn = search(child, depth - 1, statistics, ply + 1, heuristic)

        if maximizing and score > best_score:
            best_score = score
            best_turn = turn
        elif not maximizing and score < best_score:
            best_score = score
            best_turn = turn

    return best_score, best_turn
