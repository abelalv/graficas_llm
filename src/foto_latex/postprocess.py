"""Limpieza, validación y formato de la salida LaTeX.

Los motores OCR devuelven LaTeX con ruido: delimitadores repetidos, bloques
``\\begin{equation}``, espacios sobrantes o llaves desbalanceadas. Aquí se normaliza
sin reescribir la notación matemática.
"""

from __future__ import annotations

import re

from foto_latex.config import OutputMode

_FENCE_RE = re.compile(r"^\s*```(?:latex|tex)?\s*(.*?)\s*```\s*$", re.DOTALL)

_DELIMITER_RE = re.compile(
    r"^\s*(?:"
    r"\$\$(?P<double>.*)\$\$"
    r"|\$(?P<single>.*)\$"
    r"|\\\[(?P<bracket>.*)\\\]"
    r"|\\\((?P<paren>.*)\\\)"
    r"|\\begin\{(?P<env>equation\*?|displaymath|align\*?|gather\*?)\}(?P<envbody>.*?)"
    r"\\end\{(?P=env)\}"
    r")\s*$",
    re.DOTALL,
)

_ENV_WRAPPERS = (
    r"\begin{equation*}",
    r"\end{equation*}",
    r"\begin{equation}",
    r"\end{equation}",
    r"\begin{displaymath}",
    r"\end{displaymath}",
    r"\begin{align*}",
    r"\end{align*}",
    r"\begin{align}",
    r"\end{align}",
)


def strip_code_fence(text: str) -> str:
    """Quita un bloque Markdown ```latex ... ``` si el motor lo añadió."""
    match = _FENCE_RE.match(text)
    return match.group(1) if match else text


def strip_math_delimiters(text: str) -> str:
    """Quita los delimitadores matemáticos exteriores (``$$``, ``\\[``, ``$``...)."""
    match = _DELIMITER_RE.match(text)
    if not match:
        return text
    for group_name in ("bracket", "paren", "double", "single", "envbody"):
        value = match.groupdict().get(group_name)
        if value is not None:
            return value.strip()
    return text


def clean_latex(text: str) -> str:
    """Normaliza la salida cruda del motor: fences, delimitadores y espacios."""
    cleaned = strip_math_delimiters(strip_code_fence(text.strip()))
    cleaned = " ".join(cleaned.split())
    for opening, closing in zip(_ENV_WRAPPERS[::2], _ENV_WRAPPERS[1::2], strict=True):
        if cleaned.startswith(opening) and cleaned.endswith(closing):
            cleaned = cleaned[len(opening) : -len(closing)].strip()
            break
    return cleaned


def has_balanced_braces(latex: str) -> bool:
    """Comprueba llaves ``{}`` balanceadas, ignorando las escapadas con ``\\``."""
    depth = 0
    escaped = False
    for char in latex:
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def validate_latex(latex: str) -> list[str]:
    """Devuelve advertencias legibles; una lista vacía significa salida razonable."""
    warnings: list[str] = []
    if not latex:
        return ["El motor no reconoció ninguna fórmula en la imagen."]
    if not has_balanced_braces(latex):
        warnings.append("Hay llaves desbalanceadas; revisa la expresión antes de usarla.")
    if latex.count("$") % 2 != 0:
        warnings.append("Hay un número impar de '$'; el delimitador quedó abierto.")
    if r"\left" in latex and r"\right" not in latex:
        warnings.append("Aparece \\left sin \\right; el par de delimitadores está incompleto.")
    return warnings


def format_output(latex: str, mode: OutputMode = "display") -> str:
    """Envuelve el LaTeX en el delimitador pedido."""
    if mode == "raw":
        return latex
    if mode == "inline":
        return f"${latex}$"
    return f"\\[\n{latex}\n\\]"


def normalize_for_comparison(latex: str) -> str:
    """Forma canónica para métricas: sin espacios ni variantes cosméticas.

    No pretende decidir equivalencia matemática (eso lo hace SymPy en la evaluación);
    solo evita penalizar diferencias de formato que no cambian la lectura.
    """
    text = clean_latex(latex)
    text = re.sub(
        r"\\left|\\right|\\displaystyle|\\textstyle|\\!|\\,|\\;|\\:|\\quad|\\qquad", "", text
    )
    text = text.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    return re.sub(r"\s+", "", text)
