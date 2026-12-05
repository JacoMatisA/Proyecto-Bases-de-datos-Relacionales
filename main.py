"""API REST de PlayScope (FastAPI) para consultas conversacionales RAG, CLIP y métricas."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from Functions.Conexion_Bases_De_Datos import (
    buscar_imagenes_por_texto,
    buscar_por_mensaje,
    obtener_conexion,
)

app = FastAPI(
    title="PlayScope — API Híbrida Relacional-Vectorial (RAG)",
    description=(
        "Chatbot híbrido Text-to-SQL + RAG sobre PostgreSQL 16 y pgvector, "
        "búsqueda visual texto->imagen con CLIP (512d) y métricas RAGAS por chunking."
    ),
    version="2.0.0",
)


class ChatRequest(BaseModel):
    pregunta: str = Field(..., min_length=2, description="Pregunta en lenguaje natural (ES/EN)")
    id_usuario: int = Field(default=1, ge=1)
    estrategia_chunking: str = Field(
        default="semantic",
        pattern="^(fixed-size|sentence-aware|semantic|ninguna)$",
    )
    top_k: int = Field(default=5, ge=1, le=20)
    guardar_auditoria: bool = Field(default=True)


class BusquedaImagenRequest(BaseModel):
    descripcion_visual: str = Field(..., min_length=2, description="Descripción estética de la portada o captura")
    top_k: int = Field(default=5, ge=1, le=20)


@app.get("/")
def raiz():
    return {
        "proyecto": "PlayScope",
        "estado": "activo",
        "documentacion_interactiva": "/docs",
        "endpoints": ["GET /health", "POST /chat", "POST /buscar/imagen", "GET /metricas/chunking"],
    }


@app.get("/health")
def health():
    """Verifica conectividad con PostgreSQL + pgvector y conteos principales."""
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        tablas = [
            "juegos",
            "documentos",
            "imagenes",
            "resenas",
            "embeddings_texto",
            "embeddings_imagen",
            "embeddings_resenas",
            "preguntas_benchmark",
            "consultas",
            "evaluaciones",
        ]
        conteos = {}
        for t in tablas:
            cur.execute(f"SELECT COUNT(*) FROM {t};")
            conteos[t] = cur.fetchone()[0]
        cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector';")
        fila_ext = cur.fetchone()
        cur.close()
        conn.close()
        return {
            "conexion_db": "ok",
            "pgvector_version": fila_ext[0] if fila_ext else "no instalada",
            "conteos": conteos,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error de conexión a PostgreSQL: {exc}")


@app.post("/chat")
def chat(req: ChatRequest):
    """Recibe una pregunta en lenguaje natural y responde mediante el agente híbrido SQL + RAG."""
    try:
        return buscar_por_mensaje(
            contexto=req.pregunta,
            id_usuario=req.id_usuario,
            estrategia_chunking=req.estrategia_chunking,
            top_k=req.top_k,
            guardar_auditoria=req.guardar_auditoria,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/buscar/imagen")
def buscar_imagen(req: BusquedaImagenRequest):
    """Ejecuta búsqueda multimodal texto -> imagen en el espacio CLIP de 512 dimensiones (RF-03)."""
    try:
        resultados = buscar_imagenes_por_texto(req.descripcion_visual, top_k=req.top_k)
        return {"consulta": req.descripcion_visual, "resultados": resultados}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/metricas/chunking")
def metricas_chunking():
    """Consulta analítica SQL de resultados RAGAS, Hit Rate@5 y MRR agrupados por estrategia."""
    try:
        conn = obtener_conexion()
        cur = conn.cursor()
        cur.execute(
            """
            SELECT c.estrategia_chunking,
                   COUNT(e.id_eval) AS total_consultas,
                   ROUND(AVG(e.faithfulness), 3) AS avg_faithfulness,
                   ROUND(AVG(e.answer_relevancy), 3) AS avg_answer_relevancy,
                   ROUND(AVG(e.context_recall), 3) AS avg_context_recall,
                   ROUND(AVG(e.hit_rate), 3) AS avg_hit_rate,
                   ROUND(AVG(e.mrr), 3) AS avg_mrr
            FROM evaluaciones e
            JOIN consultas c ON c.id_consulta = e.id_consulta
            GROUP BY c.estrategia_chunking
            ORDER BY avg_context_recall DESC NULLS LAST, avg_mrr DESC NULLS LAST;
            """
        )
        cols = [d[0] for d in cur.description]
        filas = [dict(zip(cols, [float(v) if hasattr(v, "as_tuple") else v for v in r])) for r in cur.fetchall()]
        cur.close()
        conn.close()
        return {"comparativa_chunking": filas}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
