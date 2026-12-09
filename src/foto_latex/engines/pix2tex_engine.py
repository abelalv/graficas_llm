"""Motor por defecto: pix2tex (LaTeX-OCR).

Modelo especializado en fórmulas matemáticas, pequeño (~300 MB de pesos) y usable
en CPU. Es la opción recomendada para computadores de pocos recursos.
"""

from __future__ import annotations

import importlib.util
import threading
from typing import Any

from PIL import Image

from foto_latex.engines.base import EngineInfo, Prediction
from foto_latex.errors import MissingDependencyError

INFO = EngineInfo(
    name="pix2tex",
    display_name="pix2tex / LaTeX-OCR",
    package="pix2tex",
    notes="Especializado en fórmulas, ~300 MB, viable en CPU. Motor por defecto.",
)


class Pix2TexEngine:
    """Adaptador de ``pix2tex.cli.LatexOCR``."""

    info = INFO

    def __init__(self, seed: int = 0) -> None:
        self.seed = seed
        self._model: Any | None = None
        self._lock = threading.Lock()

    def is_available(self) -> bool:
        return importlib.util.find_spec("pix2tex") is not None

    def load(self) -> None:
        if self._model is not None:
            return
        if not self.is_available():
            raise MissingDependencyError(
                "pix2tex",
                "pix2tex",
                "Instálalo con: uv sync --extra pix2tex",
            )
        module = importlib.import_module("pix2tex.cli")
        self._model = module.LatexOCR()

    def predict(self, image: Image.Image) -> Prediction:
        # pix2tex muestrea con temperatura: fijar la semilla hace la lectura repetible.
        import torch

        # El modelo no es seguro entre hilos: la web y la CLI comparten un candado.
        with self._lock:
            self.load()
            assert self._model is not None
            torch.manual_seed(self.seed)
            latex = self._model(image)
        return Prediction(latex=str(latex))

    def unload(self) -> None:
        with self._lock:
            self._model = None
