"""Evaluación: manifiestos, métricas e informes reproducibles."""

from __future__ import annotations

from foto_latex.evaluation.dataset import EvalItem, load_manifest
from foto_latex.evaluation.equivalence import are_equivalent, parse_latex_expression
from foto_latex.evaluation.metrics import character_error_rate, exact_match, levenshtein, summarize
from foto_latex.evaluation.runner import evaluate_manifest

__all__ = [
    "EvalItem",
    "are_equivalent",
    "character_error_rate",
    "evaluate_manifest",
    "exact_match",
    "levenshtein",
    "load_manifest",
    "parse_latex_expression",
    "summarize",
]
