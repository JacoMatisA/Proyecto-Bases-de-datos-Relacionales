"""Ejecuta las consultas clásicas (C1, C2), vectoriales (V1, V2, V3) e híbridas (H1, H2, H3)
y muestra la tabla de resultados y latencias lista para la Sección 3.4 del Informe 2.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv

load_dotenv(ROOT_DIR / ".env")

from Functions.Conexion_Bases_De_Datos import obtener_conexion
from Functions.Embedding import crear_vector_de_oracion, crear_vector_texto_clip


def medir_sql(cur, sql: str, params=None):
    t0 = time.perf_counter()
    cur.execute(sql, params or ())
    filas = cur.fetchall()
    ms = (time.perf_counter() - t0) * 1000.0
    return filas, ms


def main() -> None:
    conn = obtener_conexion()
    cur = conn.cursor()
    resumen = []

    try:
        # C1
        filas, ms = medir_sql(
            cur,
            """
            SELECT j.titulo, p.nombre_plataforma, jp.precio_tienda, j.horas_historia_principal
            FROM juegos j
            JOIN juegos_plataforma jp ON jp.id_juego = j.id_juego
            JOIN plataformas p ON p.id_plataforma = jp.id_plataforma
            WHERE p.nombre_plataforma = 'PC' AND jp.precio_tienda <= 30.00 AND j.horas_historia_principal <= 15.0
            ORDER BY jp.precio_tienda ASC, j.horas_historia_principal ASC;
            """,
        )
        resumen.append(("C1", "SQL clásica: PC <= 30 USD y <= 15h", ", ".join(r[0] for r in filas[:3]), "N/A", ms))

        # C2
        filas, ms = medir_sql(
            cur,
            """
            SELECT j.titulo, doc.idioma, img.ruta_archivo
            FROM imagenes img
            JOIN documentos doc ON doc.id_doc = img.id_doc
            JOIN juegos j ON j.id_juego = doc.id_juego
            WHERE doc.idioma = 'en' AND img.tipo_imagen = 'Portada';
            """,
        )
        resumen.append(("C2", "SQL clásica: Portadas de documentos EN", ", ".join(r[0] for r in filas[:3]), "N/A", ms))

        # V1 (Texto -> Texto 384d)
        v_v1 = str(crear_vector_de_oracion("exploración libre en mundo abierto con físicas y descubrimiento", 384))
        filas, ms = medir_sql(
            cur,
            """
            SELECT j.titulo, ROUND((1 - (et.vector_embedding <=> %s::vector(384)))::numeric, 4) AS sim
            FROM embeddings_texto et
            JOIN documentos doc ON doc.id_doc = et.id_doc
            JOIN juegos j ON j.id_juego = doc.id_juego
            WHERE et.estrategia_chunking = 'semantic'
            ORDER BY et.vector_embedding <=> %s::vector(384)
            LIMIT 5;
            """,
            (v_v1, v_v1),
        )
        top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
        resumen.append(("V1", "Vectorial texto->texto (384d, semantic)", ", ".join(r[0] for r in filas[:3]), top_sim, ms))

        # V2 (Texto -> Imagen CLIP 512d)
        cur.execute("SELECT COUNT(*) FROM embeddings_imagen;")
        if cur.fetchone()[0] > 0 and os.getenv("USE_CLIP", "true").lower() == "true":
            v_clip = str(crear_vector_texto_clip("ciudad nocturna futurista con edificios de neón azul y amarillo"))
            filas, ms = medir_sql(
                cur,
                """
                SELECT j.titulo, ROUND((1 - (ei.vector_embedding <=> %s::vector(512)))::numeric, 4) AS sim
                FROM embeddings_imagen ei
                JOIN imagenes img ON img.id_img = ei.id_img
                JOIN documentos doc ON doc.id_doc = img.id_doc
                JOIN juegos j ON j.id_juego = doc.id_juego
                ORDER BY ei.vector_embedding <=> %s::vector(512)
                LIMIT 5;
                """,
                (v_clip, v_clip),
            )
            top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
            resumen.append(("V2", "Vectorial texto->imagen (CLIP 512d)", ", ".join(r[0] for r in filas[:3]), top_sim, ms))
        else:
            resumen.append(("V2", "Vectorial texto->imagen (CLIP 512d)", "(Sin vectores CLIP)", "N/A", 0.0))

        # V3 (Reseñas 384d)
        v_v3 = str(crear_vector_de_oracion("banda sonora melancólica emotiva y buena optimización en PC", 384))
        filas, ms = medir_sql(
            cur,
            """
            SELECT j.titulo, ROUND((1 - (er.vector_embedding <=> %s::vector(384)))::numeric, 4) AS sim
            FROM embeddings_resenas er
            JOIN resenas r ON r.id_resena = er.id_resena
            JOIN juegos j ON j.id_juego = r.id_juego
            ORDER BY er.vector_embedding <=> %s::vector(384)
            LIMIT 5;
            """,
            (v_v3, v_v3),
        )
        top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
        resumen.append(("V3", "Vectorial sobre reseñas (384d)", ", ".join(r[0] for r in filas[:3]), top_sim, ms))

        # H1 (Híbrida: similar a Zelda + PC + <= 30 USD + nota >= 4)
        v_h1 = str(crear_vector_de_oracion("aventura similar a Zelda con exploración libre y misterio", 384))
        filas, ms = medir_sql(
            cur,
            """
            WITH calificaciones AS (
                SELECT id_juego, ROUND(AVG(calificacion), 2) AS promedio_nota
                FROM resenas GROUP BY id_juego
            )
            SELECT DISTINCT ON (j.titulo, et.vector_embedding <=> %s::vector(384))
                   j.titulo, ROUND((1 - (et.vector_embedding <=> %s::vector(384)))::numeric, 4) AS sim
            FROM embeddings_texto et
            JOIN documentos doc ON doc.id_doc = et.id_doc
            JOIN juegos j ON j.id_juego = doc.id_juego
            JOIN juegos_plataforma jp ON jp.id_juego = j.id_juego
            JOIN plataformas p ON p.id_plataforma = jp.id_plataforma
            LEFT JOIN calificaciones c ON c.id_juego = j.id_juego
            WHERE et.estrategia_chunking = 'semantic'
              AND p.nombre_plataforma = 'PC'
              AND jp.precio_tienda <= 30.00
              AND COALESCE(c.promedio_nota, 0) >= 4.0
            ORDER BY et.vector_embedding <=> %s::vector(384), j.titulo
            LIMIT 5;
            """,
            (v_h1, v_h1, v_h1),
        )
        top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
        resumen.append(("H1", "Híbrida: tipo Zelda + PC + <=30 USD + >=4*", ", ".join(r[0] for r in filas[:3]), top_sim, ms))

        # H2 (Híbrida: terror + <= 10h)
        v_h2 = str(crear_vector_de_oracion("historia de terror opresivo y supervivencia psicológica", 384))
        filas, ms = medir_sql(
            cur,
            """
            SELECT j.titulo, ROUND((1 - (et.vector_embedding <=> %s::vector(384)))::numeric, 4) AS sim
            FROM embeddings_texto et
            JOIN documentos doc ON doc.id_doc = et.id_doc
            JOIN juegos j ON j.id_juego = doc.id_juego
            JOIN generos_juego gj ON gj.id_juego = j.id_juego
            JOIN generos g ON g.id_genero = gj.id_genero
            WHERE et.estrategia_chunking = 'semantic'
              AND j.horas_historia_principal > 0
              AND j.horas_historia_principal <= 10.0
              AND g.nombre_genero ILIKE '%%Terror%%'
            ORDER BY et.vector_embedding <=> %s::vector(384)
            LIMIT 5;
            """,
            (v_h2, v_h2),
        )
        top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
        resumen.append(("H2", "Híbrida: terror + historia <= 10h", ", ".join(r[0] for r in filas[:3]), top_sim, ms))

        # H3 (Híbrida multimodal CLIP + PC + peso <= 40 GB + crossplay)
        cur.execute("SELECT COUNT(*) FROM embeddings_imagen;")
        if cur.fetchone()[0] > 0 and os.getenv("USE_CLIP", "true").lower() == "true":
            v_h3 = str(crear_vector_texto_clip("laboratorio limpio blanco con portales azul y naranja"))
            filas, ms = medir_sql(
                cur,
                """
                SELECT j.titulo, ROUND((1 - (ei.vector_embedding <=> %s::vector(512)))::numeric, 4) AS sim
                FROM embeddings_imagen ei
                JOIN imagenes img ON img.id_img = ei.id_img
                JOIN documentos doc ON doc.id_doc = img.id_doc
                JOIN juegos j ON j.id_juego = doc.id_juego
                JOIN juegos_plataforma jp ON jp.id_juego = j.id_juego
                JOIN plataformas p ON p.id_plataforma = jp.id_plataforma
                JOIN juegos_modos_juego jmj ON jmj.id_juego = j.id_juego
                WHERE p.nombre_plataforma = 'PC'
                  AND jp.peso_gb <= 40.0
                  AND jmj.permite_crossplay = TRUE
                ORDER BY ei.vector_embedding <=> %s::vector(512)
                LIMIT 5;
                """,
                (v_h3, v_h3),
            )
            top_sim = f"{float(filas[0][1]):.4f}" if filas else "N/A"
            resumen.append(("H3", "Híbrida multimodal CLIP + PC <=40GB + crossplay", ", ".join(r[0] for r in filas[:3]), top_sim, ms))

        print("\n=== RESUMEN PARA TABLA SECCIÓN 3.4 DEL INFORME 2 ===")
        print(f"{'ID':<4} | {'Descripción':<46} | {'Top-3 títulos':<42} | {'Sim Top-1':>9} | {'ms':>7}")
        print("-" * 120)
        for cid, desc, top3, sim, ms in resumen:
            print(f"{cid:<4} | {desc:<46} | {top3[:42]:<42} | {sim:>9} | {ms:>7.2f}")
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
