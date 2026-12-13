"""Minimax entry point that uses Heuristic 2."""

from algorithms.minimax.minimax import minimax
from heuristics.heuristic_2 import evaluate_heuristic_2


def minimax_2(game, depth=2):
    """Return the best turn and score using Heuristic 2."""
    return minimax(game, depth, evaluate_heuristic_2)
