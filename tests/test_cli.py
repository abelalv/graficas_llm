"""Pruebas de la CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from foto_latex.cli import main


def _make_image(path: Path) -> Path:
    Image.new("RGB", (80, 40), "white").save(path)
    return path


def test_cli_converts_first_positional_as_image(tmp_path: Path, capsys) -> None:
    # Arrange
    image = _make_image(tmp_path / "foto.png")

    # Act
    code = main([str(image), "--engine", "fake", "--json"])

    # Assert
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["engine"] == "fake"
    assert payload["latex"]


def test_cli_writes_output_file(tmp_path: Path, capsys) -> None:
    # Arrange
    image = _make_image(tmp_path / "foto.png")
    out = tmp_path / "formula.tex"

    # Act
    code = main([str(image), "--engine", "fake", "--out", str(out)])

    # Assert
    assert code == 0
    assert out.read_text(encoding="utf-8").strip().startswith("\\[")
    assert "LaTeX guardado" in capsys.readouterr().err


def test_cli_reports_missing_image(tmp_path: Path, capsys) -> None:
    # Act
    code = main([str(tmp_path / "no-existe.png"), "--engine", "fake"])

    # Assert
    assert code == 2
    assert "Error" in capsys.readouterr().err


def test_cli_engines_command(capsys) -> None:
    # Act
    code = main(["engines"])

    # Assert
    assert code == 0
    output = capsys.readouterr().out
    assert "pix2tex" in output


def test_cli_does_not_shadow_dash_options() -> None:
    # Act
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    # Assert
    assert exc_info.value.code == 0
