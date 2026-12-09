"""Pruebas del adaptador VLM (sin descargar el modelo)."""

from __future__ import annotations

from foto_latex.engines.vlm import VlmEngine, extract_latex


def test_extract_plain_latex() -> None:
    # Act / Assert
    assert extract_latex(r"\frac{1}{2}") == r"\frac{1}{2}"


def test_extract_code_fence() -> None:
    # Act
    assert extract_latex("```latex\nx^2 + 1\n```") == "x^2 + 1"


def test_extract_math_delimiters() -> None:
    # Act / Assert
    assert extract_latex(r"The result is \[\frac{a}{b}\]") == r"\frac{a}{b}"
    assert extract_latex(r"$x = 2$") == "x = 2"


def test_extract_prefix_and_prose() -> None:
    # Act
    assert extract_latex("LaTeX: y = mx + b\nExplicación") == "y = mx + b"


def test_vlm_model_id_from_environment(monkeypatch) -> None:
    # Arrange
    monkeypatch.setenv("FOTO_LATEX_VLM_MODEL", "org/modelo")

    # Act
    engine = VlmEngine()

    # Assert
    assert engine.model_id == "org/modelo"
