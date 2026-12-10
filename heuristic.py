"""Member 3: A small spatial heuristic explained by AI Lecture 5 + Lecture 6."""

from game import get_legal_moves, setup_complete

WIN_SCORE = 100000


def can_win_next(game, player):
    """Does this player have a legal move from level 2 onto level 3?"""
    for worker_number in range(2):
        position = game["workers"][player][worker_number]
        if position is None:
            continue
        row, col = position
        if game["board"][row][col] != 2:
            continue
        for new_row, new_col in get_legal_moves(game, player, worker_number):
            if game["board"][new_row][new_col] == 3:
                return True
    return False


def position_score(game, player):
    """Reward height and free moves; penalize a trapped ground-level worker."""
    score = 0
    for worker_number in range(2):
        position = game["workers"][player][worker_number]
        if position is None:
            continue
        row, col = position
        height = game["board"][row][col]
        moves = get_legal_moves(game, player, worker_number)

        # One extra level is useful; level 2 is especially valuable.
        if height == 1:
            score += 10
        elif height == 2:
            score += 30

        # A worker with more legal moves has more options for future turns.
        score += len(moves) * 2

        if len(moves) == 0:
            if height == 0:
                score -= 25
            else:
                score -= 15
    return score


def evaluate(game):
    """A positive score is good for AI; a negative score is good for human."""
    if game["winner"] == "ai":
        return WIN_SCORE
    if game["winner"] == "human":
        return -WIN_SCORE
    if not setup_complete(game):
        return 0

    score = position_score(game, "ai") - position_score(game, "human")

    # Immediate win / threat detection from the assignment requirements.
    if can_win_next(game, "ai"):
        score += 500
    if can_win_next(game, "human"):
        score -= 500

    return score
