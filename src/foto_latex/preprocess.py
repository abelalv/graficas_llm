"""Preprocesado de la foto antes de pasarla al motor OCR.

Un modelo de fórmulas rinde mucho mejor con una imagen limpia, en escala de grises,
con la línea de texto horizontal y con margen blanco alrededor. Estas operaciones
son baratas (milisegundos) comparadas con la inferencia.
"""

from __future__ import annotations

import io
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from foto_latex.config import Settings
from foto_latex.errors import InvalidImageError

ImageSource = str | Path | bytes | Image.Image

_MAX_SKEW_DEGREES = 15.0


def load_image(source: ImageSource) -> Image.Image:
    """Carga una imagen desde una ruta, bytes o un objeto PIL ya abierto.

    Respeta la orientación EXIF (fotos tomadas en vertical) y convierte a RGB.

    Raises:
        InvalidImageError: si el archivo no se puede interpretar como imagen.
    """
    try:
        if isinstance(source, Image.Image):
            image = source.copy()
        elif isinstance(source, bytes | bytearray):
            image = Image.open(io.BytesIO(bytes(source)))
        else:
            path = Path(source).expanduser()
            if not path.is_file():
                raise InvalidImageError(f"No existe el archivo: {path}")
            image = Image.open(path)
        if image is None:
            raise InvalidImageError("La imagen no contiene datos legibles")
        image.load()
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError(f"No se pudo leer la imagen: {exc}") from exc

    transposed = ImageOps.exif_transpose(image)
    if transposed is not None:
        image = transposed
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    return image


def prepare_image(image: Image.Image, settings: Settings | None = None) -> Image.Image:
    """Aplica el preprocesado configurado y devuelve la imagen lista para el OCR."""
    settings = settings or Settings()
    prepared = image

    if settings.deskew:
        prepared = deskew(prepared)
    if settings.grayscale:
        prepared = ImageOps.grayscale(prepared)
    if settings.autocontrast:
        prepared = ImageOps.autocontrast(prepared, cutoff=1)

    prepared = _fit_size(prepared, settings.max_side, settings.min_side)
    fill = 255 if prepared.mode == "L" else (255, 255, 255)
    return ImageOps.expand(prepared, border=settings.margin, fill=fill)


def deskew(image: Image.Image) -> Image.Image:
    """Estima la inclinación dominante de la tinta y endereza la imagen.

    Usa el ángulo del eje principal de los píxeles oscuros (componentes principales).
    Es una heurística: funciona bien con una fórmula por foto y no corrige
    distorsiones de perspectiva. Sin OpenCV disponible, devuelve la imagen intacta.
    """
    try:
        import cv2  # noqa: F401  (solo para comprobar disponibilidad)
    except ImportError:
        return image

    gray = np.asarray(image.convert("L"), dtype=np.uint8)
    ink_y, ink_x = np.nonzero(gray < 180)  # tinta = píxeles oscuros
    if ink_x.size < 200:
        return image

    xs = ink_x.astype(np.float64)
    ys = ink_y.astype(np.float64)
    cov_xx = float(np.var(xs))
    cov_yy = float(np.var(ys))
    cov_xy = float(np.mean((xs - xs.mean()) * (ys - ys.mean())))
    if cov_xx + cov_yy == 0:
        return image

    angle = 0.5 * math.degrees(math.atan2(2.0 * cov_xy, cov_xx - cov_yy))
    # El eje principal puede describir la línea de texto o su perpendicular.
    if angle > 45.0:
        angle -= 90.0
    elif angle < -45.0:
        angle += 90.0
    if abs(angle) < 0.5 or abs(angle) > _MAX_SKEW_DEGREES:
        return image

    return image.rotate(
        angle,
        resample=Image.Resampling.BICUBIC,
        expand=True,
        fillcolor="white",
    )


def _fit_size(image: Image.Image, max_side: int, min_side: int) -> Image.Image:
    """Reescala manteniendo el aspecto: nunca por encima de ``max_side`` ni por debajo
    de ``min_side`` (salvo que ambas condiciones choquen, gana ``max_side``)."""
    width, height = image.size
    longest = max(width, height)
    if longest == 0:
        raise InvalidImageError("La imagen no tiene píxeles")

    scale = 1.0
    if longest > max_side:
        scale = max_side / longest
    elif longest < min_side:
        scale = min_side / longest
    if scale == 1.0:
        return image

    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    return image.resize(new_size, Image.Resampling.LANCZOS)
