"""Foto LaTeX — convierte una foto de una fórmula en LaTeX, en tu propio equipo.

El paquete está pensado para computadores de pocos recursos: el motor por defecto
(``pix2tex`` / LaTeX-OCR) corre en CPU y no requiere conexión a internet una vez
descargados los pesos.

Ejemplo mínimo::

    from foto_latex import ImageToLatex

    resultado = ImageToLatex().convert("cuaderno.jpg")
    print(resultado.output)
"""

from __future__ import annotations

from foto_latex.config import Settings
from foto_latex.pipeline import ConversionResult, ImageToLatex

__version__ = "0.1.0"

__all__ = ["ConversionResult", "ImageToLatex", "Settings", "__version__"]
