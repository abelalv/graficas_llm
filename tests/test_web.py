"""Pruebas de la API web con un motor falso (sin descargar modelos)."""

from __future__ import annotations

import io

from fastapi.testclient import TestClient
from PIL import Image

from foto_latex.engines import FakeEngine
from foto_latex.web.app import create_app


def _client(latex: str = r"\frac{1}{2}") -> TestClient:
    app = create_app(engine=FakeEngine(latex=latex))
    return TestClient(app)


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (60, 30), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def test_index_serves_html() -> None:
    # Act
    response = _client().get("/")

    # Assert
    assert response.status_code == 200
    assert "Foto LaTeX" in response.text


def test_health_reports_engine() -> None:
    # Act
    payload = _client().get("/healthz").json()

    # Assert
    assert payload["status"] == "ok"
    assert payload["engine"] == "fake"


def test_engines_endpoint() -> None:
    # Act
    payload = _client().get("/api/engines").json()

    # Assert
    assert any(engine["name"] == "pix2tex" for engine in payload["engines"])


def test_convert_returns_latex() -> None:
    # Arrange
    client = _client(r"$x^2$")

    # Act
    response = client.post(
        "/api/convert",
        files={"file": ("foto.png", _png(), "image/png")},
        data={"output": "inline"},
    )

    # Assert
    assert response.status_code == 200
    payload = response.json()
    assert payload["latex"] == "x^2"
    assert payload["output"] == "$x^2$"
    assert payload["engine"] == "fake"


def test_convert_rejects_non_image() -> None:
    # Act
    response = _client().post(
        "/api/convert",
        files={"file": ("nota.txt", b"hola", "text/plain")},
    )

    # Assert
    assert response.status_code == 400


def test_convert_rejects_empty_file() -> None:
    # Act
    response = _client().post(
        "/api/convert",
        files={"file": ("vacia.png", b"", "image/png")},
    )

    # Assert
    assert response.status_code == 400
