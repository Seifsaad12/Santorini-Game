"""Alpha-Beta entry point that uses Heuristic 2."""

from alpha_beta import alpha_beta
from heuristic_2 import evaluate_heuristic_2


def alpha_beta_2(game, depth=2):
    """Return the best turn and score using Heuristic 2 with pruning."""
    return alpha_beta(game, depth, evaluate_heuristic_2)
