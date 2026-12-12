"""Minimax entry point that uses Heuristic 2."""

from heuristic_2 import evaluate_heuristic_2
from minimax import minimax


def minimax_2(game, depth=2):
    """Return the best turn and score using Heuristic 2."""
    return minimax(game, depth, evaluate_heuristic_2)
