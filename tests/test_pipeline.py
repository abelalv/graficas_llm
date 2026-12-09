"""Pruebas del pipeline y del registro de motores."""

from __future__ import annotations

import pytest
from PIL import Image

from foto_latex.config import Settings
from foto_latex.engines import FakeEngine, describe_engines, get_engine
from foto_latex.errors import EmptyResultError, UnknownEngineError
from foto_latex.pipeline import ImageToLatex


def _image() -> Image.Image:
    return Image.new("RGB", (120, 60), "white")


def test_pipeline_cleans_engine_output() -> None:
    # Arrange
    engine = FakeEngine(latex=r"$$\frac{1}{2}$$")
    pipeline = ImageToLatex(engine=engine, settings=Settings(deskew=False, margin=0))

    # Act
    result = pipeline.convert(_image())

    # Assert
    assert result.latex == r"\frac{1}{2}"
    assert result.output == "\\[\n\\frac{1}{2}\n\\]"
    assert result.engine == "fake"
    assert result.warnings == ()
    assert result.elapsed_s >= 0


def test_pipeline_honours_output_argument() -> None:
    # Arrange
    pipeline = ImageToLatex(
        engine=FakeEngine(latex="x^2"), settings=Settings(deskew=False, margin=0)
    )

    # Act
    result = pipeline.convert(_image(), output="raw")

    # Assert
    assert result.output == "x^2"


def test_pipeline_raises_on_empty_prediction() -> None:
    # Arrange
    pipeline = ImageToLatex(engine=FakeEngine(latex="  "), settings=Settings(deskew=False))

    # Act / Assert
    with pytest.raises(EmptyResultError):
        pipeline.convert(_image())


def test_pipeline_warns_on_unbalanced_braces() -> None:
    # Arrange
    pipeline = ImageToLatex(engine=FakeEngine(latex=r"\frac{1}{2"), settings=Settings(deskew=False))

    # Act
    result = pipeline.convert(_image())

    # Assert
    assert result.warnings


def test_registry_lists_implemented_engines() -> None:
    # Act
    rows = describe_engines()

    # Assert
    names = {row["name"] for row in rows}
    assert {"pix2tex", "texify"} <= names


def test_registry_rejects_unknown_engine() -> None:
    # Act / Assert
    with pytest.raises(UnknownEngineError):
        get_engine("modelo-inventado")


def test_registry_explains_discarded_engine() -> None:
    # Act / Assert
    with pytest.raises(UnknownEngineError, match="Nougat"):
        get_engine("nougat")


def test_fake_engine_is_available() -> None:
    # Act / Assert
    assert FakeEngine().is_available()
    assert FakeEngine().predict(_image()).latex
