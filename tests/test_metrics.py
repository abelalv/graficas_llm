"""Pruebas de las métricas de evaluación."""

from __future__ import annotations

import pytest

from foto_latex.evaluation.metrics import (
    character_error_rate,
    exact_match,
    levenshtein,
    summarize,
)


def test_levenshtein_basic_cases() -> None:
    # Act / Assert
    assert levenshtein("abc", "abc") == 0
    assert levenshtein("abc", "abd") == 1
    assert levenshtein("", "abc") == 3
    assert levenshtein("kitten", "sitting") == 3


def test_cer_is_relative_to_reference() -> None:
    # Act / Assert
    assert character_error_rate("abcd", "abcd") == 0.0
    assert character_error_rate("abcd", "abce") == pytest.approx(0.25)
    assert character_error_rate("", "") == 0.0
    assert character_error_rate("", "x") == 1.0


def test_exact_match() -> None:
    # Act / Assert
    assert exact_match("x^2", "x^2")
    assert not exact_match(r"x^2", r"x^{2}")


def test_summarize_ignores_failures() -> None:
    # Arrange
    rows = [
        {"cer": 0.0, "exact": True},
        {"cer": 0.5, "exact": False},
        {"cer": None, "exact": False},
    ]

    # Act
    summary = summarize(rows)

    # Assert
    assert summary["n"] == 3
    assert summary["n_ok"] == 2
    assert summary["mean_cer"] == pytest.approx(0.25)
    assert summary["exact_match_rate"] == pytest.approx(0.5)


def test_summarize_without_valid_rows() -> None:
    # Act
    summary = summarize([{"cer": None}])

    # Assert
    assert summary["n_ok"] == 0
    assert summary["mean_cer"] is None


def test_summarize_counts_symbolic_equivalence() -> None:
    # Arrange
    rows = [
        {"cer": 0.1, "exact": False, "equivalent": True},
        {"cer": 0.2, "exact": False, "equivalent": False},
        {"cer": 0.0, "exact": True, "equivalent": True},
        {"cer": None, "exact": False, "equivalent": None},
    ]

    # Act
    summary = summarize(rows)

    # Assert
    assert summary["n_equivalent"] == 3
    assert summary["equivalent_rate"] == pytest.approx(0.6667)
