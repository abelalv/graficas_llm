"""Pruebas de limpieza y formato de LaTeX."""

from __future__ import annotations

import pytest

from foto_latex.postprocess import (
    clean_latex,
    format_output,
    has_balanced_braces,
    normalize_for_comparison,
    strip_math_delimiters,
    validate_latex,
)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (r"$$\frac{a}{b}$$", r"\frac{a}{b}"),
        (r"$x^2 + 1$", r"x^2 + 1"),
        (r"\[ x = 2 \]", "x = 2"),
        (r"\( y = 3 \)", "y = 3"),
        (r"\begin{equation} z = 4 \end{equation}", "z = 4"),
        (r"\begin{equation*} z = 4 \end{equation*}", "z = 4"),
        ("```latex\nx = 1\n```", "x = 1"),
    ],
)
def test_strip_delimiters(raw: str, expected: str) -> None:
    # Act
    cleaned = clean_latex(raw)

    # Assert
    assert cleaned == expected


def test_strip_keeps_inner_dollar() -> None:
    # Arrange
    raw = r"$a = \$5$"

    # Act / Assert
    assert strip_math_delimiters(raw) == r"a = \$5"


def test_balanced_braces_ignores_escaped() -> None:
    # Act / Assert
    assert has_balanced_braces(r"\frac{1}{2}")
    assert has_balanced_braces(r"\{ x \}")
    assert not has_balanced_braces(r"\frac{1}{2")
    assert not has_balanced_braces("}")


def test_validate_reports_common_problems() -> None:
    # Arrange
    latex = r"\left( \frac{1}{2"

    # Act
    warnings = validate_latex(latex)

    # Assert
    assert len(warnings) == 2
    assert any("llaves" in warning for warning in warnings)
    assert any(r"\left" in warning for warning in warnings)


def test_validate_empty_result() -> None:
    # Act / Assert
    assert validate_latex("") == ["El motor no reconoció ninguna fórmula en la imagen."]


def test_format_output_modes() -> None:
    # Act / Assert
    assert format_output("x", "raw") == "x"
    assert format_output("x", "inline") == "$x$"
    assert format_output("x", "display") == "\\[\nx\n\\]"


def test_normalize_ignores_cosmetic_differences() -> None:
    # Arrange
    left = r"\left( \dfrac{1}{2} \right) x"
    right = r"(\frac{1}{2})x"

    # Act / Assert
    assert normalize_for_comparison(left) == normalize_for_comparison(right)
