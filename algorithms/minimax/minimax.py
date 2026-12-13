"""Member 4: Fixed-depth Minimax (Lecture 6), without pruning."""

from game.game import apply_turn, copy_game, get_legal_turns, has_legal_turn
from heuristics.heuristic import WIN_SCORE, evaluate_heuristic_1


def minimax(game, depth=2, evaluator=evaluate_heuristic_1):
    """Return a dictionary with the best turn, its score and explored nodes."""
    if depth < 1:
        raise ValueError("depth must be at least 1")
    statistics = {"nodes": 0}
    score, turn = search(game, depth, statistics, 0, evaluator)
    return {"turn": turn, "score": score, "nodes": statistics["nodes"]}


def search(game, depth, statistics, ply, evaluator):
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
        return evaluator(game), None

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
        score, ignored_turn = search(child, depth - 1, statistics, ply + 1,
                                    evaluator)

        if maximizing and score > best_score:
            best_score = score
            best_turn = turn
        elif not maximizing and score < best_score:
            best_score = score
            best_turn = turn

    return best_score, best_turn
