"""Utilidades matemáticas vectoriales para cálculo de similitud y distancia cosenoidal."""

from typing import Sequence


def producto_punto(vector_1: Sequence[float], vector_2: Sequence[float]) -> float:
    """Calcula el producto interno entre dos vectores de igual dimensión."""
    if len(vector_1) != len(vector_2):
        raise ValueError(
            f"Los vectores deben tener la misma dimensión ({len(vector_1)} vs {len(vector_2)})."
        )
    return float(sum(a * b for a, b in zip(vector_1, vector_2)))


def norma_l2(vector: Sequence[float]) -> float:
    """Calcula la norma euclidiana (L2) de un vector."""
    return float(sum(v * v for v in vector) ** 0.5)


def similitud_coseno(vector_1: Sequence[float], vector_2: Sequence[float]) -> float:
    """Devuelve la similitud coseno en el rango [-1.0, 1.0]."""
    denom = norma_l2(vector_1) * norma_l2(vector_2)
    if denom == 0.0:
        return 0.0
    val = producto_punto(vector_1, vector_2) / denom
    return max(-1.0, min(1.0, float(val)))


def distancia_cosenoidal(vector_1: Sequence[float], vector_2: Sequence[float]) -> float:
    """Devuelve la distancia cosenoidal (1 - similitud_coseno) en [0.0, 2.0]."""
    return 1.0 - similitud_coseno(vector_1, vector_2)
