"""Pruebas de los manifiestos de evaluación."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from foto_latex.evaluation.dataset import load_manifest


def test_load_manifest_resolves_relative_images(tmp_path: Path) -> None:
    # Arrange
    manifest = tmp_path / "manifest.jsonl"
    record = {"id": "a", "image": "img/a.png", "latex": "x^2", "source": "test"}
    manifest.write_text(json.dumps(record) + "\n", encoding="utf-8")

    # Act
    items = load_manifest(manifest)

    # Assert
    assert len(items) == 1
    assert items[0].id == "a"
    assert items[0].image == (tmp_path / "img/a.png").resolve()
    assert items[0].split == "test"


def test_load_manifest_skips_blanks_and_comments(tmp_path: Path) -> None:
    # Arrange
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text(
        "# comentario\n\n" + json.dumps({"id": "a", "image": "a.png", "latex": "x"}) + "\n",
        encoding="utf-8",
    )

    # Act / Assert
    assert len(load_manifest(manifest)) == 1


def test_load_manifest_reports_missing_fields(tmp_path: Path) -> None:
    # Arrange
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text('{"id": "a"}\n', encoding="utf-8")

    # Act / Assert
    with pytest.raises(ValueError, match="faltan campos"):
        load_manifest(manifest)


def test_load_manifest_reports_invalid_json(tmp_path: Path) -> None:
    # Arrange
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text("{no es json}\n", encoding="utf-8")

    # Act / Assert
    with pytest.raises(ValueError, match="JSON inválido"):
        load_manifest(manifest)


def test_load_manifest_rejects_empty_file(tmp_path: Path) -> None:
    # Arrange
    manifest = tmp_path / "manifest.jsonl"
    manifest.write_text("# solo un comentario\n", encoding="utf-8")

    # Act / Assert
    with pytest.raises(ValueError, match="vacío"):
        load_manifest(manifest)
