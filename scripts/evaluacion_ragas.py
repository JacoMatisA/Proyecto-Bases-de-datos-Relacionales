"""Protocolo experimental controlado de chunking + evaluación RAGAS, Hit Rate@5 y MRR.
Ejecuta las preguntas de preguntas_benchmark (texto-texto e hibrida) sobre las 3 estrategias
(fixed-size, sentence-aware, semantic), guarda consultas, query_embeddings, resultados y evaluaciones,
e imprime la tabla comparativa final lista para la Sección 5.1 del Informe 2.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv

load_dotenv(ROOT_DIR / ".env")

from google import genai
from google.genai import types

from Functions.Conexion_Bases_De_Datos import obtener_conexion
from Functions.Embedding import crear_vector_de_oracion, obtener_nombre_modelo_texto

ESTRATEGIAS = ("fixed-size", "sentence-aware", "semantic")
TOP_K = 5


def generar_respuesta_rag(client: genai.Client, modelo: str, pregunta: str, contextos: list[str]) -> str:
    bloque_ctx = "\n\n".join(f"[Fragmento {i+1}]: {c}" for i, c in enumerate(contextos))
    prompt = (
        "Responde en español de forma concisa y precisa usando ÚNICAMENTE la información "
        "de los fragmentos recuperados. Si falta un dato, indícalo sin inventar.\n\n"
        f"Contexto recuperado:\n{bloque_ctx}\n\n"
        f"Pregunta: {pregunta}"
    )
    resp = client.models.generate_content(
        model=modelo,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.0),
    )
    return (resp.text or "").strip()


def evaluar_con_llm_ragas(
    client: genai.Client,
    modelo: str,
    pregunta: str,
    respuesta: str,
    contextos: list[str],
    ground_truth: str,
) -> tuple[float, float, float]:
    """
    Evalúa Faithfulness, Answer Relevancy y Context Recall en [0.0, 1.0].
    Usa Gemini como juez estructurado siguiendo las definiciones oficiales de RAGAS.
    """
    prompt = (
        "Eres un evaluador estricto de sistemas RAG siguiendo las métricas de RAGAS.\n"
        "Devuelve ÚNICAMENTE un JSON válido con tres números flotantes entre 0.0 y 1.0:\n"
        '{"faithfulness": 0.0, "answer_relevancy": 0.0, "context_recall": 0.0}\n\n'
        "- faithfulness: qué proporción de las afirmaciones de la respuesta está respaldada por el contexto.\n"
        "- answer_relevancy: qué tan pertinente y completa es la respuesta respecto a la pregunta.\n"
        "- context_recall: qué proporción de los hechos del ground_truth está cubierta por los fragmentos recuperados.\n\n"
        f"Pregunta: {pregunta}\n"
        f"Ground Truth: {ground_truth}\n"
        f"Respuesta generada: {respuesta}\n"
        f"Contextos recuperados:\n" + "\n".join(f"- {c}" for c in contextos)
    )
    resp = client.models.generate_content(
        model=modelo,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.0,
            response_mime_type="application/json",
        ),
    )
    raw = (resp.text or "{}").strip()
    match = re.search(r"\{.*\}", raw, re.S)
    data = json.loads(match.group(0) if match else "{}")

    def clamp(v) -> float:
        return round(max(0.0, min(1.0, float(v))), 3)

    return (
        clamp(data.get("faithfulness", 0.0)),
        clamp(data.get("answer_relevancy", 0.0)),
        clamp(data.get("context_recall", 0.0)),
    )


def main() -> None:
    api_key = os.getenv("API_KEY")
    if not api_key or api_key.startswith("PEGA_AQUI"):
        raise RuntimeError("Configura tu API_KEY de Gemini en .env antes de correr evaluacion_ragas.py.")

    modelo_llm = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    modelo_emb = obtener_nombre_modelo_texto()
    client = genai.Client(api_key=api_key)

    conn = obtener_conexion()
    cur = conn.cursor()

    try:
        cur.execute("SELECT id_usuario FROM usuarios ORDER BY id_usuario LIMIT 1;")
        id_usuario = cur.fetchone()[0]

        # Limpiar evaluaciones previas del benchmark para re-ejecución limpia
        cur.execute("DELETE FROM consultas WHERE id_pregunta IS NOT NULL;")
        conn.commit()

        cur.execute(
            """
            SELECT id_pregunta, texto_pregunta, ground_truth, tipo_consulta
            FROM preguntas_benchmark
            WHERE tipo_consulta IN ('texto-texto', 'hibrida')
            ORDER BY id_pregunta;
            """
        )
        preguntas = cur.fetchall()
        print(f"=== EVALUACIÓN EXPERIMENTAL: {len(preguntas)} preguntas x {len(ESTRATEGIAS)} estrategias ===")

        # Cache de embeddings por pregunta para controlar la variable entre estrategias
        cache_q_vec: dict[int, list[float]] = {}

        for id_preg, texto_preg, ground_truth, tipo_consulta in preguntas:
            if id_preg not in cache_q_vec:
                cache_q_vec[id_preg] = crear_vector_de_oracion(texto_preg, dimensionalidad=384)
            q_vec_str = str(cache_q_vec[id_preg])

            cur.execute(
                """
                SELECT id_embedding_texto
                FROM relevancia_ground_truth
                WHERE id_pregunta = %s AND es_relevante = TRUE AND id_embedding_texto IS NOT NULL;
                """,
                (id_preg,),
            )
            relevantes = {r[0] for r in cur.fetchall()}

            for estrategia in ESTRATEGIAS:
                sql_rec = """
                    SELECT et.id_embedding_texto, et.chunk_texto,
                           ROUND((1 - (et.vector_embedding <=> %s::vector(384)))::numeric, 4) AS sim
                    FROM embeddings_texto et
                    WHERE et.estrategia_chunking = %s
                    ORDER BY et.vector_embedding <=> %s::vector(384)
                    LIMIT %s;
                """
                cur.execute(sql_rec, (q_vec_str, estrategia, q_vec_str, TOP_K))
                recuperados = cur.fetchall()
                contextos = [r[1] for r in recuperados]

                respuesta = generar_respuesta_rag(client, modelo_llm, texto_preg, contextos)

                # 1. Insertar consulta
                cur.execute(
                    """
                    INSERT INTO consultas (
                        id_usuario, id_pregunta, texto_pregunta, tipo_consulta,
                        estrategia_chunking, top_k, sql_generado, respuesta_generada
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id_consulta;
                    """,
                    (
                        id_usuario,
                        id_preg,
                        texto_preg,
                        tipo_consulta,
                        estrategia,
                        TOP_K,
                        sql_rec.strip(),
                        respuesta,
                    ),
                )
                id_consulta = cur.fetchone()[0]

                # 2. Insertar query_embeddings
                cur.execute(
                    """
                    INSERT INTO query_embeddings (id_consulta, vector_texto, modelo_texto)
                    VALUES (%s, %s, %s);
                    """,
                    (id_consulta, q_vec_str, modelo_emb),
                )

                # 3. Insertar resultados y calcular Hit Rate@5 y MRR
                hit = 0.0
                mrr = 0.0
                for rank, (id_et, _txt, sim) in enumerate(recuperados, start=1):
                    sim_val = max(-1.0, min(1.0, float(sim)))
                    cur.execute(
                        """
                        INSERT INTO resultados (id_consulta, id_embedding_texto, score_similitud, orden_ranking)
                        VALUES (%s, %s, %s, %s);
                        """,
                        (id_consulta, id_et, sim_val, rank),
                    )
                    if id_et in relevantes and hit == 0.0:
                        hit = 1.0
                        mrr = round(1.0 / rank, 3)

                # 4. Métricas RAGAS
                faith, ans_rel, ctx_rec = evaluar_con_llm_ragas(
                    client, modelo_llm, texto_preg, respuesta, contextos, ground_truth
                )

                cur.execute(
                    """
                    INSERT INTO evaluaciones (
                        id_consulta, faithfulness, answer_relevancy, context_recall,
                        hit_rate, mrr, modelo_eval
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s);
                    """,
                    (id_consulta, faith, ans_rel, ctx_rec, hit, mrr, f"ragas-llm:{modelo_llm}"),
                )
                conn.commit()
                print(
                    f"[P{id_preg:02d} | {estrategia:<14}] "
                    f"Faith={faith:.3f} Rel={ans_rel:.3f} Rec={ctx_rec:.3f} Hit@5={hit:.0f} MRR={mrr:.3f}"
                )

        # Consulta analítica final para Sección 5.1 del Informe 2
        cur.execute(
            """
            SELECT c.estrategia_chunking,
                   (SELECT COUNT(*) FROM embeddings_texto et WHERE et.estrategia_chunking = c.estrategia_chunking) AS chunks_totales,
                   ROUND(AVG(e.faithfulness), 3) AS avg_faithfulness,
                   ROUND(AVG(e.answer_relevancy), 3) AS avg_answer_relevancy,
                   ROUND(AVG(e.context_recall), 3) AS avg_context_recall,
                   ROUND(AVG(e.hit_rate), 3) AS avg_hit_rate_5,
                   ROUND(AVG(e.mrr), 3) AS avg_mrr
            FROM evaluaciones e
            JOIN consultas c ON c.id_consulta = e.id_consulta
            WHERE c.id_pregunta IS NOT NULL
            GROUP BY c.estrategia_chunking
            ORDER BY avg_context_recall DESC, avg_mrr DESC;
            """
        )
        print("\n=== RESUMEN COMPARATIVO PARA TABLA SECCIÓN 5.1 DEL INFORME 2 ===")
        print(f"{'Estrategia':<16} | {'Chunks':>6} | {'Faith':>6} | {'AnsRel':>6} | {'CtxRec':>6} | {'Hit@5':>6} | {'MRR':>6}")
        print("-" * 70)
        for row in cur.fetchall():
            print(f"{row[0]:<16} | {row[1]:>6} | {float(row[2]):>6.3f} | {float(row[3]):>6.3f} | {float(row[4]):>6.3f} | {float(row[5]):>6.3f} | {float(row[6]):>6.3f}")
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
