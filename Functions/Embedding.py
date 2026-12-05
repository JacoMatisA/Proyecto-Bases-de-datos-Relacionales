"""Módulo de generación de embeddings textuales (384d) y multimodales CLIP (512d)."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MODELO_TEXTO_GEMINI = "gemini-embedding-001"
MODELO_TEXTO_LOCAL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
MODELO_CLIP_IMAGEN = "openai/clip-vit-base-patch32"
MODELO_CLIP_TEXTO_MULTILINGUE = "sentence-transformers/clip-ViT-B-32-multilingual-v1"


@lru_cache(maxsize=1)
def _get_genai_client():
    from google import genai

    api_key = os.getenv("API_KEY")
    if not api_key or api_key.startswith("PEGA_AQUI"):
        raise RuntimeError(
            "Falta configurar API_KEY en el archivo .env para usar Gemini API."
        )
    return genai.Client(api_key=api_key)


@lru_cache(maxsize=1)
def _get_local_text_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODELO_TEXTO_LOCAL)


@lru_cache(maxsize=1)
def _get_clip_vision_bundle():
    """Carga CLIP ViT-B/32 (imagen -> 512d) procesando píxeles cargados con PIL."""
    import torch
    from transformers import CLIPModel, CLIPProcessor

    model = CLIPModel.from_pretrained(MODELO_CLIP_IMAGEN)
    processor = CLIPProcessor.from_pretrained(MODELO_CLIP_IMAGEN)
    model.eval()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device)
    return model, processor, device


@lru_cache(maxsize=1)
def _get_clip_text_multilingual_model():
    """Carga codificador de texto multilingüe alineado al espacio CLIP ViT-B/32 (512d)."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODELO_CLIP_TEXTO_MULTILINGUE)


def obtener_nombre_modelo_texto() -> str:
    provider = os.getenv("EMBEDDING_PROVIDER", "gemini").strip().lower()
    return MODELO_TEXTO_LOCAL if provider == "local" else MODELO_TEXTO_GEMINI


def _normalizar_l2(vec: list[float]) -> list[float]:
    norma = sum(v * v for v in vec) ** 0.5
    if norma == 0.0:
        return vec
    return [float(v / norma) for v in vec]


def crear_vector_de_oracion(oracion: str, dimensionalidad: int = 384) -> list[float]:
    """
    Genera un embedding textual de 384 dimensiones (o la dimensión indicada).
    - Si EMBEDDING_PROVIDER=gemini: usa gemini-embedding-001 (output_dimensionality=dimensionalidad).
    - Si EMBEDDING_PROVIDER=local: usa paraphrase-multilingual-MiniLM-L12-v2 (384d).
    """
    if not oracion or not oracion.strip():
        raise ValueError("El texto a vectorizar no puede estar vacío.")

    provider = os.getenv("EMBEDDING_PROVIDER", "gemini").strip().lower()
    if provider == "local":
        model = _get_local_text_model()
        vec = model.encode(oracion.strip(), normalize_embeddings=True).tolist()
        if len(vec) != dimensionalidad:
            raise ValueError(
                f"El modelo local produce {len(vec)} dimensiones, pero se solicitaron {dimensionalidad}."
            )
        return [float(x) for x in vec]

    from google.genai import types

    client = _get_genai_client()
    response = client.models.embed_content(
        model=MODELO_TEXTO_GEMINI,
        contents=oracion.strip(),
        config=types.EmbedContentConfig(output_dimensionality=dimensionalidad),
    )
    vec = [float(x) for x in response.embeddings[0].values]
    return _normalizar_l2(vec)


def crear_vector_texto_clip(texto: str) -> list[float]:
    """
    Codifica una consulta textual (ES/EN) al espacio latente CLIP de 512 dimensiones
    usando sentence-transformers/clip-ViT-B-32-multilingual-v1 (RF-03).
    """
    if not texto or not texto.strip():
        raise ValueError("El texto para búsqueda visual CLIP no puede estar vacío.")

    model = _get_clip_text_multilingual_model()
    vec = model.encode(texto.strip(), normalize_embeddings=True).tolist()
    return [float(x) for x in vec]


def crear_vector_imagen_clip(ruta_archivo: str | Path) -> list[float]:
    """
    Calcula el embedding visual CLIP ViT-B/32 (512d) directamente sobre los píxeles
    del archivo de imagen cargado con PIL. Nunca vectoriza la cadena de texto ruta_archivo.
    """
    import torch

    path = Path(ruta_archivo)
    if not path.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de imagen: {path}")

    imagen_pil = Image.open(path).convert("RGB")
    model, processor, device = _get_clip_vision_bundle()
    inputs: dict[str, Any] = processor(images=imagen_pil, return_tensors="pt")
    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        features = model.get_image_features(**inputs)
        # Compatibilidad entre versiones de transformers (Tensor vs BaseModelOutputWithPooling)
        if not isinstance(features, torch.Tensor):
            features = features.pooler_output
        features = features / features.norm(p=2, dim=-1, keepdim=True)

    return [float(x) for x in features[0].cpu().tolist()]
