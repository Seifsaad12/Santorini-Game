"""Member 5: Fixed-depth Minimax improved by Alpha-Beta Pruning."""

from game import apply_turn, copy_game, get_legal_turns, has_legal_turn
from heuristic import WIN_SCORE, evaluate


def move_priority(game, turn):
    """Simple search ordering: try immediate wins and higher moves first."""
    worker_number, destination, build_position = turn
    if build_position is None:
        return 10000
    move_row, move_col = destination
    build_row, build_col = build_position
    move_height = game["board"][move_row][move_col]
    build_height = game["board"][build_row][build_col]
    return 10 * move_height + build_height


def alpha_beta(game, depth=2, heuristic=2):
    if depth < 1:
        raise ValueError("depth must be at least 1")
    if heuristic not in [1, 2]:
        raise ValueError("heuristic must be 1 or 2")
    statistics = {"nodes": 0, "cutoffs": 0}
    score, turn = search(game, depth, -float("inf"), float("inf"), statistics, 0, heuristic)
    return {"turn": turn, "score": score,
            "nodes": statistics["nodes"], "cutoffs": statistics["cutoffs"]}


def search(game, depth, alpha, beta, statistics, ply, heuristic=2):
    statistics["nodes"] += 1

    if game["winner"] is not None:
        if game["winner"] == "ai":
            return WIN_SCORE - ply, None
        return -WIN_SCORE + ply, None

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

    # Searching strong moves first often makes pruning more effective.
    turns.sort(key=lambda turn: move_priority(game, turn), reverse=True)
    maximizing = game["current_player"] == "ai"
    best_score = -float("inf") if maximizing else float("inf")
    best_turn = None

    for turn in turns:
        child = copy_game(game)
        apply_turn(child, turn)
        score, ignored_turn = search(child, depth - 1, alpha, beta,
                                     statistics, ply + 1, heuristic)
        if maximizing:
            if score > best_score:
                best_score = score
                best_turn = turn
            alpha = max(alpha, best_score)
        else:
            if score < best_score:
                best_score = score
                best_turn = turn
            beta = min(beta, best_score)

        if alpha >= beta:
            statistics["cutoffs"] += 1
            break

    return best_score, best_turn
