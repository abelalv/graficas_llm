"""Equivalencia simbólica de expresiones LaTeX con SymPy.

El CER mide parecido textual; dos LaTeX distintos pueden representar la misma
matemática (``\\frac{1}{2}`` y ``\\frac{2}{4}``). Esta capa responde una pregunta
distinta: ¿el OCR cambió el **significado** de la fórmula?

Devuelve ``None`` cuando la comparación no es posible (LaTeX inválido o comandos que
SymPy no entiende), para no contar esos casos como aciertos ni como errores.
"""

from __future__ import annotations

import re
from typing import Any

from sympy import simplify
from sympy.core.relational import Relational
from sympy.parsing.latex import parse_latex

from foto_latex.postprocess import clean_latex

_MAX_LENGTH = 500
_LAYOUT_COMMANDS = re.compile(
    r"\\(?:textstyle|displaystyle|scriptstyle|left|right|!|,|;|:|quad|qquad|bigl|bigr)"
)
# SymPy convierte comandos de estilo desconocidos en símbolos (``\mathbf`` -> ``mathbf``).
# Si aparecen, la comparación no es fiable y se descarta.
_STYLE_TOKENS = {
    "mathbf",
    "mathrm",
    "mathit",
    "mathsf",
    "mathtt",
    "text",
    "textbf",
    "textit",
    "operatorname",
    "boldsymbol",
    "textstyle",
    "displaystyle",
}


def _prepare(latex: str) -> str:
    text = clean_latex(latex)
    text = _LAYOUT_COMMANDS.sub("", text)
    return text.strip()


def parse_latex_expression(latex: str) -> Any | None:
    """Convierte LaTeX en expresión SymPy; ``None`` si no se puede interpretar."""
    text = _prepare(latex)
    if not text or len(text) > _MAX_LENGTH:
        return None
    try:
        expression = parse_latex(text, strict=True)
    except Exception:  # SymPy lanza tipos variados según el comando desconocido
        return None
    symbols = {str(symbol) for symbol in getattr(expression, "free_symbols", set())}
    if symbols & _STYLE_TOKENS:
        return None
    return expression


def are_equivalent(reference: str, hypothesis: str) -> bool | None:
    """``True``/``False`` si ambas se pueden interpretar; ``None`` si no.

    Para ecuaciones se acepta equivalencia salvo factor constante (``x = 1`` y
    ``2x = 2``); para expresiones se exige la misma función, no una proporcional.
    """
    left = parse_latex_expression(reference)
    right = parse_latex_expression(hypothesis)
    if left is None or right is None:
        return None

    left_is_relation = isinstance(left, Relational)
    right_is_relation = isinstance(right, Relational)
    if left_is_relation != right_is_relation:
        return False

    left_side = (left.lhs - left.rhs) if left_is_relation else left
    right_side = (right.lhs - right.rhs) if right_is_relation else right

    try:
        if simplify(left_side - right_side) == 0:
            return True
    except Exception:
        return None

    if not left_is_relation:
        return False
    if right_side == 0 or left_side == 0:
        return bool(simplify(left_side) == 0 and simplify(right_side) == 0)
    try:
        ratio = simplify(left_side / right_side)
    except Exception:
        return None
    return bool(ratio != 0 and not ratio.free_symbols)
