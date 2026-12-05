"""Script de ingesta completa para PlayScope (Entrega 2).
Carga las 25 tablas, genera los 3 tipos de chunking (fixed-size, sentence-aware, semantic),
calcula embeddings textuales (384d), embeddings de reseñas (384d), embeddings visuales CLIP (512d)
sobre píxeles cargados con PIL, y puebla preguntas_benchmark y relevancia_ground_truth.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

# Permite ejecutar: python scripts/ingesta.py desde la raíz del proyecto
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from dotenv import load_dotenv

load_dotenv(ROOT_DIR / ".env")

from Functions.Chunking import generar_chunks_todas_estrategias
from Functions.Conexion_Bases_De_Datos import obtener_conexion
from Functions.Embedding import (
    MODELO_CLIP_IMAGEN,
    MODELO_CLIP_TEXTO_MULTILINGUE,
    crear_vector_de_oracion,
    crear_vector_imagen_clip,
    crear_vector_texto_clip,
    obtener_nombre_modelo_texto,
)
from scripts.datos_semilla import (
    DESARROLLADORAS,
    FAVORITOS,
    GENEROS,
    JUEGOS,
    MODOS_JUEGO,
    PLATAFORMAS,
    PREGUNTAS_BENCHMARK,
    RECOMENDACIONES,
    RESENAS,
    USUARIOS,
)


def aplicar_schema_si_vacia(cur) -> None:
    """Si la tabla juegos no existe todavía, ejecuta schema.sql automáticamente."""
    cur.execute("SELECT to_regclass('public.juegos');")
    if cur.fetchone()[0] is None:
        print("-> No se detectaron tablas; ejecutando schema.sql...")
        ddl = (ROOT_DIR / "schema.sql").read_text(encoding="utf-8")
        cur.execute(ddl)


def limpiar_datos(cur) -> None:
    """Limpia los datos existentes reiniciando secuencias para una ingesta idempotente."""
    cur.execute(
        """
        TRUNCATE TABLE
            evaluaciones, relevancia_ground_truth, resultados, query_embeddings, consultas,
            embeddings_resenas, embeddings_imagen, embeddings_texto, imagenes, documentos,
            recomendaciones, favoritos, resenas, juegos_modos_juego, juegos_plataforma,
            generos_juego, participaciones, juegos, preguntas_benchmark, personajes,
            generos, modos_juego, plataformas, desarrolladoras, usuarios
        RESTART IDENTITY CASCADE;
        """
    )


def main() -> None:
    usar_clip = os.getenv("USE_CLIP", "true").strip().lower() == "true"
    modelo_texto = obtener_nombre_modelo_texto()
    print(f"=== INGESTA PLAYSCOPE | Modelo texto: {modelo_texto} | CLIP: {usar_clip} ===")

    conn = obtener_conexion()
    cur = conn.cursor()

    try:
        aplicar_schema_si_vacia(cur)
        conn.commit()
        limpiar_datos(cur)
        conn.commit()

        # 1. Tablas maestras
        dev_ids = {}
        for nombre, pais in DESARROLLADORAS:
            cur.execute(
                "INSERT INTO desarrolladoras (nombre_desarrolladora, pais_desarrolladora) VALUES (%s, %s) RETURNING id_desarrolladora;",
                (nombre, pais),
            )
            dev_ids[nombre] = cur.fetchone()[0]

        plat_ids = {}
        for nombre, fab in PLATAFORMAS:
            cur.execute(
                "INSERT INTO plataformas (nombre_plataforma, fabricante_plataforma) VALUES (%s, %s) RETURNING id_plataforma;",
                (nombre, fab),
            )
            plat_ids[nombre] = cur.fetchone()[0]

        modo_ids = {}
        for nombre, req_con, desc in MODOS_JUEGO:
            cur.execute(
                "INSERT INTO modos_juego (nombre_modo, requiere_conexion, descripcion_modo) VALUES (%s, %s, %s) RETURNING id_modo;",
                (nombre, req_con, desc),
            )
            modo_ids[nombre] = cur.fetchone()[0]

        gen_ids = {}
        for nombre, desc in GENEROS:
            cur.execute(
                "INSERT INTO generos (nombre_genero, descripcion_genero) VALUES (%s, %s) RETURNING id_genero;",
                (nombre, desc),
            )
            gen_ids[nombre] = cur.fetchone()[0]

        usr_ids = {}
        for nombre, correo, estado in USUARIOS:
            cur.execute(
                "INSERT INTO usuarios (nombre_usuario, correo_usuario, estado) VALUES (%s, %s, %s) RETURNING id_usuario;",
                (nombre, correo, estado),
            )
            usr_ids[nombre] = cur.fetchone()[0]

        # 2. Juegos, asociativas, documentos e imágenes
        juego_ids = {}
        doc_por_titulo = {}
        img_por_titulo = {}
        resena_por_titulo = {}

        for g in JUEGOS:
            cur.execute(
                """
                INSERT INTO juegos (
                    id_desarrolladora, titulo, descripcion, clasificacion_edad,
                    horas_historia_principal, horas_extras, horas_completista100
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id_juego;
                """,
                (
                    dev_ids[g["desarrolladora"]],
                    g["titulo"],
                    g["descripcion"],
                    g["clasificacion_edad"],
                    g["horas_historia"],
                    g["horas_extras"],
                    g["horas_100"],
                ),
            )
            id_juego = cur.fetchone()[0]
            juego_ids[g["titulo"]] = id_juego

            for nombre_gen, es_princ, orden, peso in g["generos"]:
                cur.execute(
                    "INSERT INTO generos_juego (id_juego, id_genero, es_principal, orden_prioridad, peso_relevancia) VALUES (%s, %s, %s, %s, %s);",
                    (id_juego, gen_ids[nombre_gen], es_princ, orden, peso),
                )

            for nombre_plat, peso_gb, fecha_lanz, precio in g["plataformas"]:
                cur.execute(
                    "INSERT INTO juegos_plataforma (id_juego, id_plataforma, peso_gb, fecha_lanzamiento, precio_tienda) VALUES (%s, %s, %s, %s, %s);",
                    (id_juego, plat_ids[nombre_plat], peso_gb, fecha_lanz, precio),
                )

            for nombre_modo, max_jug, split, cross in g["modos"]:
                cur.execute(
                    "INSERT INTO juegos_modos_juego (id_juego, id_modo, maximo_jugadores, soporte_pantalla_dividida, permite_crossplay) VALUES (%s, %s, %s, %s, %s);",
                    (id_juego, modo_ids[nombre_modo], max_jug, split, cross),
                )

            for nombre_per, bio, papel, es_jug in g["personajes"]:
                cur.execute(
                    "INSERT INTO personajes (nombre_personaje, biografia) VALUES (%s, %s) RETURNING id_personaje;",
                    (nombre_per, bio),
                )
                id_per = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO participaciones (id_personaje, id_juego, papel_personaje, es_jugable) VALUES (%s, %s, %s, %s);",
                    (id_per, id_juego, papel, es_jug),
                )

            cur.execute(
                """
                INSERT INTO documentos (id_juego, titulo, idioma, fuente, contenido_texto)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_doc;
                """,
                (id_juego, g["titulo"], g["idioma"], g["fuente"], g["contenido_texto"]),
            )
            id_doc = cur.fetchone()[0]
            doc_por_titulo[g["titulo"]] = (id_doc, g["idioma"], g["contenido_texto"])

            ruta_img, desc_img, tipo_img = g["imagen"]
            cur.execute(
                """
                INSERT INTO imagenes (id_doc, ruta_archivo, descripcion, tipo_imagen, formato)
                VALUES (%s, %s, %s, %s, 'JPEG')
                RETURNING id_img;
                """,
                (id_doc, ruta_img, desc_img, tipo_img),
            )
            img_por_titulo[g["titulo"]] = (cur.fetchone()[0], ruta_img, desc_img)

        # 3. Comunidad: reseñas, favoritos, recomendaciones
        for usr, titulo, calif, contenido, horas in RESENAS:
            cur.execute(
                """
                INSERT INTO resenas (id_usuario, id_juego, calificacion, contenido_resena, horas_jugadas)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_resena;
                """,
                (usr_ids[usr], juego_ids[titulo], calif, contenido, horas),
            )
            id_res = cur.fetchone()[0]
            resena_por_titulo.setdefault(titulo, []).append((id_res, contenido))

        for usr, titulo, nota in FAVORITOS:
            cur.execute(
                "INSERT INTO favoritos (id_usuario, id_juego, nota_personal) VALUES (%s, %s, %s);",
                (usr_ids[usr], juego_ids[titulo], nota),
            )

        for usr, titulo, score, motivo in RECOMENDACIONES:
            cur.execute(
                "INSERT INTO recomendaciones (id_usuario, id_juego, score_afinidad, motivo) VALUES (%s, %s, %s, %s);",
                (usr_ids[usr], juego_ids[titulo], score, motivo),
            )

        conn.commit()
        print(f"-> Catálogo relacional cargado ({len(JUEGOS)} juegos, {len(RESENAS)} reseñas).")

        # 4. Chunking y vectorización de texto (3 estrategias)
        tiempos = {"fixed-size": 0.0, "sentence-aware": 0.0, "semantic": 0.0}
        conteos = {"fixed-size": 0, "sentence-aware": 0, "semantic": 0}
        emb_texto_por_titulo: dict[str, list[int]] = {t: [] for t in juego_ids}

        cache_oraciones: dict[str, list[float]] = {}

        def vectorizar_cached(txt: str) -> list[float]:
            if txt not in cache_oraciones:
                cache_oraciones[txt] = crear_vector_de_oracion(txt, dimensionalidad=384)
            return cache_oraciones[txt]

        for titulo, (id_doc, idioma, contenido) in doc_por_titulo.items():
            print(f"-> Procesando chunks (3 estrategias) para: {titulo} [{idioma}]")
            t0 = time.perf_counter()
            grupos = generar_chunks_todas_estrategias(
                contenido, idioma=idioma, titulo=titulo, umbral_semantico=0.80, vectorizador=vectorizar_cached
            )
            t_split = time.perf_counter() - t0

            for estrategia, lista_chunks in grupos.items():
                te0 = time.perf_counter()
                for cid, chunk_txt in enumerate(lista_chunks):
                    vec = vectorizar_cached(chunk_txt)
                    cur.execute(
                        """
                        INSERT INTO embeddings_texto (
                            id_doc, chunk_id, estrategia_chunking, chunk_texto, vector_embedding, modelo
                        )
                        VALUES (%s, %s, %s, %s, %s, %s)
                        RETURNING id_embedding_texto;
                        """,
                        (id_doc, cid, estrategia, chunk_txt, str(vec), modelo_texto),
                    )
                    emb_texto_por_titulo[titulo].append(cur.fetchone()[0])
                    conteos[estrategia] += 1
                tiempos[estrategia] += (time.perf_counter() - te0) + (t_split / 3.0)
            conn.commit()

        # 5. Vectorización de reseñas comunitarias (384d)
        t_res0 = time.perf_counter()
        emb_resena_por_titulo: dict[str, list[int]] = {t: [] for t in juego_ids}
        total_emb_res = 0
        for titulo, lista_res in resena_por_titulo.items():
            for id_res, contenido_res in lista_res:
                vec_r = vectorizar_cached(f"[{titulo}]: {contenido_res}")
                cur.execute(
                    """
                    INSERT INTO embeddings_resenas (id_resena, vector_embedding, modelo)
                    VALUES (%s, %s, %s)
                    RETURNING id_embedding_resena;
                    """,
                    (id_res, str(vec_r), modelo_texto),
                )
                emb_resena_por_titulo[titulo].append(cur.fetchone()[0])
                total_emb_res += 1
        t_res = time.perf_counter() - t_res0
        conn.commit()
        print(f"-> Reseñas vectorizadas: {total_emb_res} ({t_res:.2f} s)")

        # 6. Vectorización visual CLIP (512d sobre píxeles PIL)
        t_img0 = time.perf_counter()
        emb_imagen_por_titulo: dict[str, int] = {}
        total_emb_img = 0
        if usar_clip:
            print("-> Cargando modelos CLIP (ViT-B/32 píxeles + texto multilingüe 512d)...")
            for titulo, (id_img, ruta_rel, desc_img) in img_por_titulo.items():
                ruta_abs = ROOT_DIR / ruta_rel
                vec_vis = crear_vector_imagen_clip(ruta_abs)
                vec_desc = crear_vector_texto_clip(desc_img) if desc_img else None
                cur.execute(
                    """
                    INSERT INTO embeddings_imagen (
                        id_img, vector_embedding, vector_descripcion, modelo_imagen, modelo_texto_clip
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id_embedding_imagen;
                    """,
                    (
                        id_img,
                        str(vec_vis),
                        str(vec_desc) if vec_desc is not None else None,
                        MODELO_CLIP_IMAGEN,
                        MODELO_CLIP_TEXTO_MULTILINGUE,
                    ),
                )
                emb_imagen_por_titulo[titulo] = cur.fetchone()[0]
                total_emb_img += 1
            conn.commit()
        t_img = time.perf_counter() - t_img0
        print(f"-> Imágenes vectorizadas con CLIP: {total_emb_img} ({t_img:.2f} s)")

        # 7. Preguntas de benchmark y relevancia_ground_truth (para Hit Rate@5 y MRR)
        total_rel = 0
        for pregunta, gt, tipo, idioma, target_titles in PREGUNTAS_BENCHMARK:
            cur.execute(
                """
                INSERT INTO preguntas_benchmark (texto_pregunta, ground_truth, tipo_consulta, idioma)
                VALUES (%s, %s, %s, %s)
                RETURNING id_pregunta;
                """,
                (pregunta, gt, tipo, idioma),
            )
            id_preg = cur.fetchone()[0]

            for titulo in target_titles:
                if tipo == "texto-imagen" and titulo in emb_imagen_por_titulo:
                    cur.execute(
                        """
                        INSERT INTO relevancia_ground_truth (id_pregunta, id_embedding_imagen, es_relevante, grado_relevancia)
                        VALUES (%s, %s, TRUE, 3);
                        """,
                        (id_preg, emb_imagen_por_titulo[titulo]),
                    )
                    total_rel += 1
                elif tipo == "resenas":
                    for id_er in emb_resena_por_titulo.get(titulo, []):
                        cur.execute(
                            """
                            INSERT INTO relevancia_ground_truth (id_pregunta, id_embedding_resena, es_relevante, grado_relevancia)
                            VALUES (%s, %s, TRUE, 3);
                            """,
                            (id_preg, id_er),
                        )
                        total_rel += 1
                else:
                    for id_et in emb_texto_por_titulo.get(titulo, []):
                        cur.execute(
                            """
                            INSERT INTO relevancia_ground_truth (id_pregunta, id_embedding_texto, es_relevante, grado_relevancia)
                            VALUES (%s, %s, TRUE, 3);
                            """,
                            (id_preg, id_et),
                        )
                        total_rel += 1
        conn.commit()

        print("\n=== RESUMEN PARA TABLA SECCIÓN 2 DEL INFORME 2 ===")
        print(f"{'Tabla destino':<22} | {'Estrategia / Modalidad':<28} | {'Registros':>9} | {'Tiempo (s)':>10}")
        print("-" * 78)
        for est in ("fixed-size", "sentence-aware", "semantic"):
            print(f"{'embeddings_texto':<22} | {est:<28} | {conteos[est]:>9} | {tiempos[est]:>10.2f}")
        print(f"{'embeddings_imagen':<22} | {'CLIP ViT-B/32 (512d)':<28} | {total_emb_img:>9} | {t_img:>10.2f}")
        print(f"{'embeddings_resenas':<22} | {'Reseñas comunidad (384d)':<28} | {total_emb_res:>9} | {t_res:>10.2f}")
        print(f"\nPreguntas benchmark: {len(PREGUNTAS_BENCHMARK)} | Juicios relevancia_ground_truth: {total_rel}")
        print("Ingesta completada con éxito.")
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()
