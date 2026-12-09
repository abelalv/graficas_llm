"""Motor falso para pruebas y demostraciones sin descargar pesos."""

from __future__ import annotations

from PIL import Image

from foto_latex.engines.base import EngineInfo, Prediction

INFO = EngineInfo(
    name="fake",
    display_name="Fake (pruebas)",
    package="",
    notes="Devuelve una fórmula fija. Solo para tests y demos.",
)

DEFAULT_LATEX = r"\frac{1}{2} x^{2} + 3x - 5 = 0"


class FakeEngine:
    """Motor determinista: no mira la imagen, devuelve ``latex``."""

    info = INFO

    def __init__(self, latex: str = DEFAULT_LATEX) -> None:
        self.latex = latex

    def is_available(self) -> bool:
        return True

    def load(self) -> None:
        return None

    def predict(self, image: Image.Image) -> Prediction:
        return Prediction(latex=self.latex, confidence=1.0)

    def unload(self) -> None:
        return None
