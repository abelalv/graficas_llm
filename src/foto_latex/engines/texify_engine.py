"""Adaptador experimental para Texify (documentos y fórmulas).

Texify es más preciso que pix2tex en páginas completas, pero necesita más memoria y,
en CPU, es notablemente más lento. Se deja como extra opcional (``uv sync --extra
texify``) y su API puede cambiar entre versiones.
"""

from __future__ import annotations

import importlib.util
import threading
from typing import Any

from PIL import Image

from foto_latex.engines.base import EngineInfo, Prediction
from foto_latex.errors import MissingDependencyError

INFO = EngineInfo(
    name="texify",
    display_name="Texify (experimental)",
    package="texify",
    notes="Más preciso en documentos; pesado. Recomendado solo con GPU.",
)


class TexifyEngine:
    """Adaptador de ``texify.inference.batch_inference``."""

    info = INFO

    def __init__(self) -> None:
        self._model: Any | None = None
        self._processor: Any | None = None
        self._lock = threading.Lock()

    def is_available(self) -> bool:
        return importlib.util.find_spec("texify") is not None

    def load(self) -> None:
        if self._model is not None:
            return
        if not self.is_available():
            raise MissingDependencyError(
                "texify",
                "texify",
                "Instálalo con: uv sync --extra texify",
            )
        model_module = importlib.import_module("texify.model.model")
        processor_module = importlib.import_module("texify.model.processor")
        self._model = model_module.load_model()
        self._processor = processor_module.load_processor()

    def predict(self, image: Image.Image) -> Prediction:
        inference = importlib.import_module("texify.inference")

        with self._lock:
            self.load()
            results = inference.batch_inference([image], self._model, self._processor)
        return Prediction(latex=str(results[0]))

    def unload(self) -> None:
        with self._lock:
            self._model = None
            self._processor = None
