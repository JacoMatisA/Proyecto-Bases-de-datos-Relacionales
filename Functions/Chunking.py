"""Implementación de las tres estrategias de chunking para PlayScope:
1. fixed-size (chunk_size=256 tokens, overlap=32 tokens)
2. sentence-aware (máx. 5 oraciones, overlap=1 oración, spaCy ES/EN)
3. semantic (agrupamiento por similitud coseno >= 0.80 con embeddings 384d)
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Callable

from Functions.OperacionesVectoriales import similitud_coseno


@lru_cache(maxsize=2)
def _cargar_spacy(idioma: str):
    """Carga el modelo spaCy correspondiente al idioma ('es' o 'en'), o None si no está instalado."""
    try:
        import spacy
    except ImportError:
        return None

    nombre_modelo = "es_core_news_sm" if idioma == "es" else "en_core_web_sm"
    try:
        return spacy.load(nombre_modelo, disable=["ner", "lemmatizer"])
    except OSError:
        nlp = spacy.blank("es" if idioma == "es" else "en")
        nlp.add_pipe("sentencizer")
        return nlp


def dividir_en_oraciones(texto: str, idioma: str = "en") -> list[str]:
    """Segmenta un documento en oraciones completas respetando límites sintácticos (sin cortar en comas)."""
    texto_limpio = re.sub(r"\s+", " ", texto or "").strip()
    if not texto_limpio:
        return []

    nlp = _cargar_spacy(idioma)
    if nlp is not None:
        doc = nlp(texto_limpio)
        oraciones = [s.text.strip() for s in doc.sents if s.text.strip()]
        if oraciones:
            return oraciones

    # Respaldo determinista por puntuación final de oración
    partes = re.split(r"(?<=[.!?])\s+", texto_limpio)
    return [p.strip() for p in partes if p.strip()]


def _aplicar_prefijo_titulo(chunk: str, titulo: str | None) -> str:
    if titulo and titulo.strip():
        return f"[{titulo.strip()}]: {chunk.strip()}"
    return chunk.strip()


def chunking_fixed_size(
    texto: str,
    chunk_size: int = 256,
    overlap: int = 32,
    titulo: str | None = None,
) -> list[str]:
    """Estrategia 1: División por tamaño fijo en tokens con solapamiento (TokenTextSplitter)."""
    texto_limpio = (texto or "").strip()
    if not texto_limpio:
        return []

    try:
        from langchain_text_splitters import TokenTextSplitter

        splitter = TokenTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
        crudos = splitter.split_text(texto_limpio)
    except Exception:
        # Respaldo aproximado por palabras si tiktoken/langchain no está disponible
        palabras = texto_limpio.split()
        paso = max(1, chunk_size - overlap)
        crudos = [
            " ".join(palabras[i : i + chunk_size])
            for i in range(0, len(palabras), paso)
        ]

    return [_aplicar_prefijo_titulo(c, titulo) for c in crudos if c.strip()]


def chunking_sentence_aware(
    texto: str,
    idioma: str = "en",
    max_oraciones: int = 5,
    overlap: int = 1,
    titulo: str | None = None,
) -> list[str]:
    """Estrategia 2: División respetando límites de oración (máx. 5 oraciones, overlap 1)."""
    oraciones = dividir_en_oraciones(texto, idioma=idioma)
    if not oraciones:
        return []

    paso = max(1, max_oraciones - overlap)
    chunks: list[str] = []
    i = 0
    while i < len(oraciones):
        grupo = oraciones[i : i + max_oraciones]
        chunks.append(_aplicar_prefijo_titulo(" ".join(grupo), titulo))
        if i + max_oraciones >= len(oraciones):
            break
        i += paso
    return chunks


def chunking_semantico(
    texto: str,
    idioma: str = "en",
    umbral_coseno: float = 0.80,
    titulo: str | None = None,
    vectorizador: Callable[[str], list[float]] | None = None,
) -> list[str]:
    """
    Estrategia 3: Agrupamiento semántico secuencial de oraciones.
    - Calcula el embedding (384d) de cada oración.
    - Agrupa oraciones consecutivas cuya similitud coseno >= umbral_coseno (distancia <= 1 - umbral_coseno).
    - Nunca descarta oraciones: cuando cambia el tema, cierra el bloque actual y abre uno nuevo.
    """
    oraciones = dividir_en_oraciones(texto, idioma=idioma)
    if not oraciones:
        return []
    if len(oraciones) == 1:
        return [_aplicar_prefijo_titulo(oraciones[0], titulo)]

    if vectorizador is None:
        from Functions.Embedding import crear_vector_de_oracion
        embed_fn = lambda s: crear_vector_de_oracion(s, dimensionalidad=384)
    else:
        embed_fn = vectorizador
    vectores = [embed_fn(oracion) for oracion in oraciones]

    bloques: list[list[str]] = [[oraciones[0]]]
    for idx in range(1, len(oraciones)):
        sim = similitud_coseno(vectores[idx - 1], vectores[idx])
        if sim >= umbral_coseno:
            bloques[-1].append(oraciones[idx])
        else:
            bloques.append([oraciones[idx]])

    return [_aplicar_prefijo_titulo(" ".join(bloque), titulo) for bloque in bloques]


def generar_chunks_todas_estrategias(
    texto: str,
    idioma: str = "en",
    titulo: str | None = None,
    umbral_semantico: float = 0.80,
    vectorizador: Callable[[str], list[float]] | None = None,
) -> dict[str, list[str]]:
    """Devuelve un diccionario con los chunks generados por las tres estrategias obligatorias."""
    return {
        "fixed-size": chunking_fixed_size(texto, chunk_size=256, overlap=32, titulo=titulo),
        "sentence-aware": chunking_sentence_aware(
            texto, idioma=idioma, max_oraciones=5, overlap=1, titulo=titulo
        ),
        "semantic": chunking_semantico(
            texto,
            idioma=idioma,
            umbral_coseno=umbral_semantico,
            titulo=titulo,
            vectorizador=vectorizador,
        ),
    }
