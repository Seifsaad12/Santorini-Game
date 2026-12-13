"""Second hand-designed evaluation function for Santorini."""

from game.game import get_legal_moves, setup_complete
from heuristics.heuristic import WIN_SCORE, can_win_next


def position_score_2(game, player):
    """Reward tower progress, central control, and available movement."""
    score = 0
    for worker_number in range(2):
        position = game["workers"][player][worker_number]
        if position is None:
            continue

        row, col = position
        height = game["board"][row][col]
        distance_from_center = abs(row - 2) + abs(col - 2)

        score += height * 8
        score += max(0, 4 - distance_from_center) * 3
        score += len(get_legal_moves(game, player, worker_number))

    return score


def evaluate_heuristic_2(game):
    """Score tower progress, central control, mobility, and winning threats."""
    if game["winner"] == "ai":
        return WIN_SCORE
    if game["winner"] == "human":
        return -WIN_SCORE
    if not setup_complete(game):
        return 0

    score = position_score_2(game, "ai") - position_score_2(game, "human")
    if can_win_next(game, "ai"):
        score += 500
    if can_win_next(game, "human"):
        score -= 500
    return score
