"""Métricas de la evaluación foto → LaTeX.

Se comparan cadenas LaTeX normalizadas. La métrica principal es el **CER**
(*character error rate*), que es robusto con fórmulas cortas donde una sola
equivalencia exacta es demasiado estricta.
"""

from __future__ import annotations

import statistics
from collections.abc import Iterable, Mapping
from typing import cast


def levenshtein(reference: str, hypothesis: str) -> int:
    """Distancia de edición con dos filas de memoria (O(min(n, m)))."""
    if len(reference) < len(hypothesis):
        reference, hypothesis = hypothesis, reference
    previous = list(range(len(hypothesis) + 1))
    for i, ref_char in enumerate(reference, start=1):
        current = [i]
        for j, hyp_char in enumerate(hypothesis, start=1):
            cost = 0 if ref_char == hyp_char else 1
            current.append(min(current[j - 1] + 1, previous[j] + 1, previous[j - 1] + cost))
        previous = current
    return previous[-1]


def character_error_rate(reference: str, hypothesis: str) -> float:
    """CER = distancia / longitud de la referencia. ``0.0`` es perfecto."""
    if not reference:
        return 0.0 if not hypothesis else 1.0
    return levenshtein(reference, hypothesis) / len(reference)


def exact_match(reference: str, hypothesis: str) -> bool:
    """Igualdad exacta tras la normalización que aplique quien llama."""
    return reference == hypothesis


def summarize(rows: Iterable[Mapping[str, object]]) -> dict[str, float | int | None]:
    """Agrega una lista de resultados con ``cer`` (float) y ``exact`` (bool)."""
    rows = list(rows)
    valid = [row for row in rows if isinstance(row.get("cer"), float | int)]
    equivalent = [row["equivalent"] for row in rows if isinstance(row.get("equivalent"), bool)]
    if not valid:
        return {
            "n": len(rows),
            "n_ok": 0,
            "n_equivalent": len(equivalent),
            "mean_cer": None,
            "median_cer": None,
            "exact_match_rate": None,
            "equivalent_rate": None,
        }
    cers = [cast(float, row["cer"]) for row in valid]
    exact = [bool(row.get("exact")) for row in valid]
    return {
        "n": len(rows),
        "n_ok": len(valid),
        "n_equivalent": len(equivalent),
        "mean_cer": round(statistics.fmean(cers), 4),
        "median_cer": round(statistics.median(cers), 4),
        "exact_match_rate": round(sum(exact) / len(exact), 4),
        "equivalent_rate": round(sum(1 for value in equivalent if value) / len(equivalent), 4)
        if equivalent
        else None,
    }
