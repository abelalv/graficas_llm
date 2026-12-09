"""Adaptador experimental para un LLM multimodal pequeño (VLM).

No es un OCR especializado: se usa **solo como línea base de comparación**. Un VLM
general pequeño suele transcribir peor las fórmulas y consume mucha más memoria que
pix2tex. El modelo se elige con la variable de entorno ``FOTO_LATEX_VLM_MODEL``.

Requiere el extra ``texify`` (que ya trae transformers) o instalar transformers/torch.
"""

from __future__ import annotations

import gc
import importlib.util
import os
import re
import threading
from typing import Any

from PIL import Image

from foto_latex.engines.base import EngineInfo, Prediction
from foto_latex.errors import MissingDependencyError

DEFAULT_MODEL = "HuggingFaceTB/SmolVLM-500M-Instruct"
PROMPT = (
    "Transcribe the handwritten mathematical formula in the image to LaTeX. "
    "Return only the LaTeX code, without explanations, delimiters or Markdown."
)

INFO = EngineInfo(
    name="vlm",
    display_name="VLM pequeño (línea base)",
    package="transformers",
    notes="LLM general pequeño; más lento y menos preciso en fórmulas. Solo comparación.",
)

_FENCE = re.compile(r"```(?:latex|tex)?\s*(.*?)```", re.DOTALL)
_MATH = (
    re.compile(r"\\\[(.*?)\\\]", re.DOTALL),
    re.compile(r"\$\$(.*?)\$\$", re.DOTALL),
    re.compile(r"\$(.*?)\$", re.DOTALL),
)
_PREFIX = re.compile(r"^(?:latex|laTeX|LaTeX)\s*[:=]\s*", re.IGNORECASE)


def extract_latex(text: str) -> str:
    """Recorta la respuesta del VLM: fences, delimitadores y prosa alrededor."""
    candidate = text.strip()
    fence = _FENCE.search(candidate)
    if fence:
        candidate = fence.group(1).strip()
    for pattern in _MATH:
        match = pattern.search(candidate)
        if match:
            candidate = match.group(1).strip()
            break
    candidate = _PREFIX.sub("", candidate).strip()
    return candidate.splitlines()[0].strip() if candidate else ""


class VlmEngine:
    """Envuelve ``AutoModelForImageTextToText`` de transformers en CPU."""

    info = INFO

    def __init__(self, model_id: str | None = None, max_new_tokens: int | None = None) -> None:
        self.model_id = model_id or os.environ.get("FOTO_LATEX_VLM_MODEL", DEFAULT_MODEL)
        self.max_new_tokens = max_new_tokens or int(
            os.environ.get("FOTO_LATEX_VLM_MAX_TOKENS", "96")
        )
        self._model: Any | None = None
        self._processor: Any | None = None
        self._lock = threading.Lock()

    def is_available(self) -> bool:
        return importlib.util.find_spec("transformers") is not None

    def load(self) -> None:
        if self._model is not None:
            return
        if not self.is_available():
            raise MissingDependencyError(
                "vlm",
                "transformers",
                "Instálalo con: uv sync --extra texify (incluye transformers y torch)",
            )
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        dtypes = {
            "float32": torch.float32,
            "bfloat16": torch.bfloat16,
            "float16": torch.float16,
        }
        dtype_name = os.environ.get("FOTO_LATEX_VLM_DTYPE", "float32")
        dtype = dtypes.get(dtype_name, torch.float32)
        self._processor = AutoProcessor.from_pretrained(self.model_id)
        self._model = AutoModelForImageTextToText.from_pretrained(
            self.model_id,
            torch_dtype=dtype,
        )
        self._model.to("cpu")
        self._model.eval()

    def predict(self, image: Image.Image) -> Prediction:
        with self._lock:
            self.load()
            assert self._model is not None
            assert self._processor is not None
            import torch

            image = image.convert("RGB")
            image.thumbnail((768, 768), Image.Resampling.LANCZOS)
            messages = [
                {
                    "role": "user",
                    "content": [{"type": "image"}, {"type": "text", "text": PROMPT}],
                }
            ]
            prompt = self._processor.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            inputs = self._processor(text=[prompt], images=[image], return_tensors="pt")
            with torch.inference_mode():
                generated = self._model.generate(
                    **inputs,
                    max_new_tokens=self.max_new_tokens,
                    do_sample=False,
                )
            prompt_length = inputs["input_ids"].shape[1]
            decoded = self._processor.batch_decode(
                generated[:, prompt_length:], skip_special_tokens=True
            )[0]
        return Prediction(latex=extract_latex(decoded))

    def unload(self) -> None:
        with self._lock:
            self._model = None
            self._processor = None
            gc.collect()
