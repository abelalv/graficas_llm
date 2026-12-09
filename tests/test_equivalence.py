"""Pruebas de equivalencia simbólica."""

from __future__ import annotations

from foto_latex.evaluation.equivalence import are_equivalent, parse_latex_expression


def test_parses_simple_expression() -> None:
    # Act
    expr = parse_latex_expression(r"\frac{1}{2} x^{2}")

    # Assert
    assert expr is not None


def test_unparseable_returns_none() -> None:
    # Act / Assert
    assert parse_latex_expression("") is None
    assert parse_latex_expression(r"\comandoinventado{") is None


def test_equivalent_fractions() -> None:
    # Act / Assert
    assert are_equivalent(r"\frac{1}{2}", r"\frac{2}{4}") is True


def test_equivalent_expressions() -> None:
    # Act / Assert
    assert are_equivalent("x + x", "2x") is True
    assert are_equivalent("x^2", "x^{2}") is True


def test_non_equivalent_expressions() -> None:
    # Act / Assert
    assert are_equivalent("x^2", "x^3") is False
    assert are_equivalent("x", "2x") is False


def test_equation_equivalence_up_to_constant() -> None:
    # Act / Assert
    assert are_equivalent("x = 1", "2x = 2") is True
    assert are_equivalent("x = 1", "x = 2") is False


def test_layout_commands_are_ignored() -> None:
    # Act / Assert
    assert are_equivalent(r"\textstyle{\frac{1}{2}}", r"\frac{1}{2}") is True


def test_incomparable_types_return_none_or_false() -> None:
    # Act
    result = are_equivalent("x = 1", "x")

    # Assert
    assert result is False
