"""Configuración del pipeline foto → LaTeX.

Los valores por defecto están ajustados a fotos de cuaderno tomadas con un teléfono
y a equipos sin GPU. Se pueden sobreescribir por CLI, por la API web o en código.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

OutputMode = Literal["display", "inline", "raw"]

DEFAULT_ENGINE = "pix2tex"


@dataclass(frozen=True, slots=True)
class Settings:
    """Parámetros del preprocesado y del formato de salida.

    Attributes:
        engine: Nombre del motor OCR (ver ``foto_latex.engines``).
        max_side: Lado máximo, en píxeles, al que se reescala la imagen.
        min_side: Lado mínimo; las imágenes muy pequeñas se amplían para el OCR.
        margin: Margen blanco añadido alrededor de la fórmula (píxeles).
        grayscale: Convierte a escala de grises antes del OCR.
        autocontrast: Normaliza el contraste; útil con fotos oscuras o con sombras.
        deskew: Endereza la fórmula si la foto quedó inclinada (requiere OpenCV).
        output: ``display`` (``\\[ ... \\]``), ``inline`` (``$ ... $``) o ``raw``.
    """

    engine: str = DEFAULT_ENGINE
    max_side: int = 1600
    min_side: int = 64
    margin: int = 24
    grayscale: bool = True
    autocontrast: bool = True
    deskew: bool = True
    output: OutputMode = "display"

    def __post_init__(self) -> None:
        if self.max_side < self.min_side:
            raise ValueError("max_side debe ser mayor o igual que min_side")
        if self.margin < 0:
            raise ValueError("margin no puede ser negativo")
        if self.output not in ("display", "inline", "raw"):
            raise ValueError(f"output inválido: {self.output!r}")
