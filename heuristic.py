"""Member 3: Two DIFFERENT spatial heuristic functions (AI Lecture 5/6).

H1: Height + mobility (simple positional strategy).
H2: Height + mobility + trapped-worker penalties + immediate win threats.

Both scores use AI as MAX (positive) and human as MIN (negative).
"""

from game import get_legal_moves, setup_complete

WIN_SCORE = 100000


def can_win_next(game, player):
    """Check whether a worker can step from level 2 onto level 3 to win."""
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


def simple_position_score(game, player):
    """Heuristic 1: prefer height and available moves, no tactical lookahead."""
    score = 0
    for worker_number in range(2):
        position = game["workers"][player][worker_number]
        if position is None:
            continue
        row, col = position
        height = game["board"][row][col]
        moves = get_legal_moves(game, player, worker_number)

        if height == 1:
            score += 10
        elif height == 2:
            score += 30
        score += len(moves) * 2
    return score


def position_score(game, player):
    """Heuristic 2: positional score with extra trapped-worker penalties."""
    score = simple_position_score(game, player)
    for worker_number in range(2):
        position = game["workers"][player][worker_number]
        if position is None:
            continue
        row, col = position
        height = game["board"][row][col]
        moves = get_legal_moves(game, player, worker_number)

        if len(moves) == 0:
            if height == 0:
                score -= 25
            else:
                score -= 15
    return score


def terminal_or_setup_score(game):
    """Return a score for terminal/unset positions; otherwise return None."""
    if game["winner"] == "ai":
        return WIN_SCORE
    if game["winner"] == "human":
        return -WIN_SCORE
    if not setup_complete(game):
        return 0
    return None


def evaluate_h1(game):
    """Heuristic 1: HIGH GROUND + MOBILITY only."""
    special_score = terminal_or_setup_score(game)
    if special_score is not None:
        return special_score
    return simple_position_score(game, "ai") - simple_position_score(game, "human")


def evaluate_h2(game):
    """Heuristic 2: HEIGHT + TRAP PENALTIES + IMMEDIATE WIN THREATS."""
    special_score = terminal_or_setup_score(game)
    if special_score is not None:
        return special_score

    score = position_score(game, "ai") - position_score(game, "human")
    if can_win_next(game, "ai"):
        score += 500
    if can_win_next(game, "human"):
        score -= 500
    return score


def evaluate(game, heuristic=2):
    """Select H1/H2. Default to H2 to preserve earlier GUI behavior."""
    if heuristic == 1:
        return evaluate_h1(game)
    if heuristic == 2:
        return evaluate_h2(game)
    raise ValueError("heuristic must be 1 or 2")
