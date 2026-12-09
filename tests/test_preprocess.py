"""Pruebas del preprocesado de imagen."""

from __future__ import annotations

import io

import pytest
from PIL import Image

from foto_latex.config import Settings
from foto_latex.errors import InvalidImageError
from foto_latex.preprocess import load_image, prepare_image


def _png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def test_load_image_from_bytes() -> None:
    # Arrange
    raw = _png_bytes(Image.new("RGB", (40, 20), "white"))

    # Act
    image = load_image(raw)

    # Assert
    assert image.size == (40, 20)


def test_load_image_rejects_garbage() -> None:
    # Act / Assert
    with pytest.raises(InvalidImageError):
        load_image(b"esto no es una imagen")


def test_prepare_downscales_and_adds_margin() -> None:
    # Arrange
    image = Image.new("RGB", (4000, 1000), "white")
    settings = Settings(deskew=False, max_side=1000, min_side=64, margin=10)

    # Act
    prepared = prepare_image(image, settings)

    # Assert
    assert prepared.mode == "L"
    assert prepared.size == (1020, 270)


def test_prepare_upscales_small_images() -> None:
    # Arrange
    image = Image.new("RGB", (20, 10), "white")
    settings = Settings(deskew=False, max_side=1000, min_side=100, margin=0)

    # Act
    prepared = prepare_image(image, settings)

    # Assert
    assert prepared.size == (100, 50)
