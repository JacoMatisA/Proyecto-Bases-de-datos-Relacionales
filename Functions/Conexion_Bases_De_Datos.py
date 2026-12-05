"""Agente conversacional híbrido (Text-to-SQL + RAG pgvector) y utilidades de conexión para PlayScope."""

from __future__ import annotations

import datetime
import decimal
import os
import re
import uuid
from typing import Any

import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types

from Functions.Embedding import (
    MODELO_CLIP_TEXTO_MULTILINGUE,
    crear_vector_de_oracion,
    crear_vector_texto_clip,
    obtener_nombre_modelo_texto,
)

load_dotenv()

_conn = None
_cur = None
_genai_client = None

_SCHEMAS_EXCLUIDOS = ("pg_catalog", "information_schema", "neon_auth")
_COMANDO_PROHIBIDO_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE|"
    r"MERGE|CALL|DO|COPY|LOCK|VACUUM|REINDEX|CLUSTER|EXECUTE|PREPARE|DEALLOCATE|"
    r"COMMENT|SECURITY)\b",
    re.IGNORECASE,
)
_SQL_LEXER_RE = re.compile(
    r"'(?:''|[^'])*'"
    r'|"(?:""|[^"])*"'
    r"|--[^\r\n]*"
    r"|/\*[\s\S]*?\*/"
    r"|'?\{\{EMBEDDING:(?:(?!\}\}).)*\}\}'?"
)
_DOLLAR_QUOTE_RE = re.compile(r"\$[A-Za-z0-9_]*\$")
_EMBEDDING_PLACEHOLDER_RE = re.compile(
    r"'?\{\{EMBEDDING:((?:(?!\}\}).)*?)(?:\|(\d+))?\}\}'?"
)
_VECTOR_DIM_RE = re.compile(r"^vector\((\d+)\)$")

_HERRAMIENTA_SQL = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="ejecutar_sql",
            description=(
                "Ejecuta una consulta PostgreSQL de solo lectura (SELECT o WITH ... SELECT) "
                "sobre la base de datos PlayScope. Para búsqueda semántica con pgvector usa "
                "{{EMBEDDING:texto a buscar|384}}::vector en tablas textuales (embeddings_texto, "
                "embeddings_resenas) o {{EMBEDDING:descripcion visual|512}}::vector en embeddings_imagen (CLIP)."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "sql": types.Schema(
                        type=types.Type.STRING,
                        description=(
                            "Consulta SQL válida en PostgreSQL (solo SELECT o WITH ... SELECT). "
                            "No incluyas columnas de tipo vector en el SELECT; úsalas solo en ORDER BY o expresiones de distancia."
                        ),
                    ),
                },
                required=["sql"],
            ),
        )
    ]
)


def _get_client() -> genai.Client:
    global _genai_client
    if _genai_client is None:
        api_key = os.getenv("API_KEY")
        if not api_key or api_key.startswith("PEGA_AQUI"):
            raise RuntimeError(
                "Falta configurar API_KEY en .env para ejecutar el agente conversacional Gemini."
            )
        _genai_client = genai.Client(api_key=api_key)
    return _genai_client


def obtener_conexion():
    """Devuelve una conexión nueva o activa hacia PostgreSQL usando API_KEY_DB."""
    db_url = os.getenv("API_KEY_DB")
    if not db_url:
        raise RuntimeError("Falta configurar API_KEY_DB en el archivo .env.")
    return psycopg2.connect(db_url)


def _reconectar():
    """Abre una nueva conexión y cursor persistentes para el agente."""
    global _conn, _cur
    try:
        if _conn is not None and not getattr(_conn, "closed", 0):
            _conn.close()
    except Exception:
        pass
    _conn = obtener_conexion()
    _cur = _conn.cursor()
    return _conn, _cur


def _asegurar_conexion():
    """Garantiza que la conexión esté activa y limpia cualquier transacción previa."""
    global _conn, _cur
    if _conn is None or getattr(_conn, "closed", 0):
        return _reconectar()
    try:
        _conn.rollback()
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        return _reconectar()
    return _conn, _cur


def _ident_seguro(schema: str, tabla: str, columna: str | None = None) -> str:
    s = schema.replace('"', '""')
    t = tabla.replace('"', '""')
    if columna is None:
        return f'"{s}"."{t}"'
    c = columna.replace('"', '""')
    return f'"{s}"."{t}"."{c}"'


def _reemplazar_token_sql(match: re.Match[str]) -> str:
    texto = match.group(0)
    if texto.startswith("--") or texto.startswith("/*"):
        return " "
    return " __TOK__ "


def _validar_sql_solo_lectura(sql: str) -> str:
    """Valida que la consulta sea una única sentencia SELECT o WITH ... SELECT de solo lectura."""
    if not sql or not sql.strip():
        raise ValueError("La consulta SQL está vacía.")

    limpio = sql.strip()
    if limpio.startswith("```"):
        limpio = re.sub(r"^```[a-zA-Z]*\s*", "", limpio)
        limpio = re.sub(r"\s*```$", "", limpio).strip()

    limpio = limpio.rstrip("; \t\r\n")
    if not limpio:
        raise ValueError("La consulta SQL está vacía.")

    if _DOLLAR_QUOTE_RE.search(limpio):
        raise ValueError("No se permiten bloques dollar-quoted en consultas de lectura.")

    enmascarado = _SQL_LEXER_RE.sub(_reemplazar_token_sql, limpio).strip()
    if ";" in enmascarado:
        raise ValueError("Solo se permite una única consulta SQL por llamada.")

    match_inicio = re.match(r"^([A-Za-z_]+)\b", enmascarado)
    if not match_inicio or match_inicio.group(1).upper() not in ("SELECT", "WITH"):
        raise ValueError("Solo se permiten consultas de lectura (SELECT o WITH ... SELECT).")

    match_prohibido = _COMANDO_PROHIBIDO_RE.search(enmascarado)
    if match_prohibido:
        raise ValueError(
            f"Operación no permitida en consulta de solo lectura: {match_prohibido.group(1).upper()}."
        )

    return limpio


def _expandir_embeddings_en_sql(
    sql: str, cache_vectores: dict[tuple[str, int], list[float]]
) -> tuple[str, tuple[str, ...] | None]:
    """
    Reemplaza marcadores {{EMBEDDING:texto|dim}} por parámetros vectoriales seguros (%s).
    - dim == 512 -> Enruta al codificador textual multilingüe CLIP (RF-03, embeddings_imagen).
    - dim != 512 (por defecto 384) -> Enruta a crear_vector_de_oracion (embeddings_texto / resenas).
    """
    matches = list(_EMBEDDING_PLACEHOLDER_RE.finditer(sql))
    if not matches:
        return sql, None

    partes: list[str] = []
    params: list[str] = []
    pos = 0

    for match in matches:
        partes.append(sql[pos : match.start()].replace("%", "%%"))
        texto_busqueda = match.group(1).strip()
        if not texto_busqueda:
            raise ValueError("El texto dentro de {{EMBEDDING:...}} no puede estar vacío.")

        dim = int(match.group(2)) if match.group(2) else 384
        if dim <= 0:
            raise ValueError(f"La dimensión del embedding debe ser positiva, recibido: {dim}.")

        clave = (texto_busqueda, dim)
        if clave not in cache_vectores:
            if dim == 512:
                cache_vectores[clave] = crear_vector_texto_clip(texto_busqueda)
            else:
                cache_vectores[clave] = crear_vector_de_oracion(
                    texto_busqueda, dimensionalidad=dim
                )

        params.append(str(cache_vectores[clave]))
        partes.append("%s")
        pos = match.end()

    partes.append(sql[pos:].replace("%", "%%"))
    return "".join(partes), tuple(params)


def _serializar_valor(valor: Any, max_texto: int = 2000) -> Any:
    """Convierte tipos de PostgreSQL a valores JSON simples y compactos."""
    if valor is None or isinstance(valor, (bool, int, float)):
        return valor
    if isinstance(valor, decimal.Decimal):
        return float(valor)
    if isinstance(valor, (datetime.datetime, datetime.date, datetime.time)):
        return valor.isoformat()
    if isinstance(valor, uuid.UUID):
        return str(valor)
    if isinstance(valor, (bytes, bytearray, memoryview)):
        return f"<binario {len(valor)} bytes>"
    if isinstance(valor, (list, tuple)):
        if len(valor) > 20 and all(isinstance(x, (int, float)) for x in valor[:10]):
            return f"<vector({len(valor)}) omitido>"
        return [_serializar_valor(x, max_texto=max_texto) for x in valor[:50]]

    texto = str(valor)
    if len(texto) > 200 and texto.startswith("[") and texto.endswith("]"):
        return "<vector omitido>"
    if len(texto) > max_texto:
        return texto[:max_texto] + "... [truncado]"
    return texto


def _obtener_esquema_bd() -> str:
    """Inspecciona dinámicamente tablas, columnas, llaves, vectores y población en PostgreSQL."""
    for intento in range(2):
        conn, cur = _asegurar_conexion()
        try:
            cur.execute(
                """
                SELECT
                    n.nspname AS schema_name,
                    c.relname AS table_name,
                    c.relkind::text AS relkind,
                    a.attname AS column_name,
                    format_type(a.atttypid, a.atttypmod) AS data_type
                FROM pg_attribute a
                JOIN pg_class c ON a.attrelid = c.oid
                JOIN pg_namespace n ON c.relnamespace = n.oid
                WHERE a.attnum > 0
                  AND NOT a.attisdropped
                  AND c.relkind IN ('r', 'p', 'v', 'm')
                  AND n.nspname <> ALL(%s)
                  AND n.nspname NOT LIKE 'pg_%%'
                ORDER BY (n.nspname <> 'public'), n.nspname, c.relname, a.attnum;
                """,
                (list(_SCHEMAS_EXCLUIDOS),),
            )
            columnas_raw = cur.fetchall()

            if not columnas_raw:
                conn.rollback()
                return "No se encontraron tablas de usuario en la base de datos conectada."

            cur.execute(
                """
                SELECT
                    tc.table_schema,
                    tc.table_name,
                    tc.constraint_type,
                    kcu.column_name,
                    ccu.table_schema AS foreign_table_schema,
                    ccu.table_name AS foreign_table_name,
                    ccu.column_name AS foreign_column_name
                FROM information_schema.table_constraints AS tc
                JOIN information_schema.key_column_usage AS kcu
                  ON tc.constraint_name = kcu.constraint_name
                 AND tc.table_schema = kcu.table_schema
                LEFT JOIN information_schema.constraint_column_usage AS ccu
                  ON ccu.constraint_name = tc.constraint_name
                 AND ccu.constraint_schema = tc.table_schema
                WHERE tc.constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
                  AND tc.table_schema <> ALL(%s)
                  AND tc.table_schema NOT LIKE 'pg_%%';
                """,
                (list(_SCHEMAS_EXCLUIDOS),),
            )
            constraints_raw = cur.fetchall()
            conn.rollback()
            break
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            if intento == 1:
                raise
            _reconectar()

    pks: dict[tuple[str, str], set[str]] = {}
    fks: dict[tuple[str, str, str], str] = {}
    for schema, tabla, tipo_c, col, f_schema, f_tabla, f_col in constraints_raw:
        if tipo_c == "PRIMARY KEY":
            pks.setdefault((schema, tabla), set()).add(col)
        elif tipo_c == "FOREIGN KEY" and f_tabla and f_col:
            fks[(schema, tabla, col)] = f"{f_schema}.{f_tabla}.{f_col}"

    tablas: dict[tuple[str, str], dict[str, Any]] = {}
    for schema, tabla, relkind, col, data_type in columnas_raw:
        info = tablas.setdefault((schema, tabla), {"relkind": str(relkind).strip(), "columnas": []})
        info["columnas"].append((col, data_type))

    tablas_base = [k for k, v in tablas.items() if v["relkind"] in ("r", "p")]
    estado_datos: dict[tuple[str, str], bool] = {}
    if 0 < len(tablas_base) <= 50:
        unions = []
        for schema, tabla in tablas_base:
            etiqueta = f"{schema}.{tabla}".replace("'", "''")
            unions.append(
                f"SELECT '{etiqueta}' AS tabla, EXISTS(SELECT 1 FROM {_ident_seguro(schema, tabla)}) AS con_datos"
            )
        try:
            conn, cur = _asegurar_conexion()
            cur.execute(" UNION ALL ".join(unions) + ";")
            for nombre_full, con_datos in cur.fetchall():
                s, t = nombre_full.split(".", 1)
                estado_datos[(s, t)] = bool(con_datos)
            conn.rollback()
        except psycopg2.Error:
            conn.rollback()

    lineas: list[str] = []
    for (schema, tabla), info in tablas.items():
        tipo_txt = " (vista)" if info["relkind"] in ("v", "m") else ""
        estado_txt = ""
        if (schema, tabla) in estado_datos:
            estado_txt = " [con datos]" if estado_datos[(schema, tabla)] else " [vacía]"
        lineas.append(f"Tabla {schema}.{tabla}{tipo_txt}{estado_txt}:")

        for col, data_type in info["columnas"]:
            etiquetas: list[str] = []
            if col in pks.get((schema, tabla), set()):
                etiquetas.append("PK")
            if (schema, tabla, col) in fks:
                etiquetas.append(f"FK -> {fks[(schema, tabla, col)]}")

            match_dim = _VECTOR_DIM_RE.match(data_type)
            if match_dim:
                etiquetas.append(f"VECTOR dim={match_dim.group(1)}")
            elif data_type == "vector":
                etiquetas.append("VECTOR")

            sufijo = f" [{' | '.join(etiquetas)}]" if etiquetas else ""
            lineas.append(f"  - {col}: {data_type}{sufijo}")

    return "\n".join(lineas)


def _ejecutar_sql_lectura(
    sql: str,
    cache_vectores: dict[tuple[str, int], list[float]],
    max_filas: int = 50,
) -> dict[str, Any]:
    """Valida y ejecuta una consulta SELECT/WITH en transacción de solo lectura."""
    try:
        sql_limpio = _validar_sql_solo_lectura(sql)
        sql_final, params = _expandir_embeddings_en_sql(sql_limpio, cache_vectores)
    except Exception as exc:
        return {"error": str(exc)}

    for intento in range(2):
        conn, cur = _asegurar_conexion()
        try:
            cur.execute("SET TRANSACTION READ ONLY;")
            cur.execute("SET LOCAL statement_timeout = '10000';")
            if params is not None:
                cur.execute(sql_final, params)
            else:
                cur.execute(sql_final)

            columnas = [desc[0] for desc in cur.description] if cur.description else []
            filas_raw = cur.fetchmany(max_filas + 1) if columnas else []
            conn.rollback()

            truncado = len(filas_raw) > max_filas
            filas_a_enviar = filas_raw[:max_filas]
            filas_serializadas = [
                [_serializar_valor(celda) for celda in fila]
                for fila in filas_a_enviar
            ]
            return {
                "columnas": columnas,
                "filas": filas_serializadas,
                "total_filas_devueltas": len(filas_serializadas),
                "truncado": truncado,
            }
        except (psycopg2.OperationalError, psycopg2.InterfaceError) as exc:
            if intento == 1:
                return {"error": f"Error de conexión a PostgreSQL: {exc}"}
            _reconectar()
        except psycopg2.Error as exc:
            try:
                conn.rollback()
            except Exception:
                pass
            return {"error": f"Error SQL: {exc}"}

    return {"error": "No fue posible ejecutar la consulta SQL."}


def _inferir_tipo_consulta(sqls_ejecutados: list[str]) -> str:
    combinado = " ".join(sqls_ejecutados).lower()
    usa_vector = "<=>" in combinado
    if not usa_vector:
        return "sql"
    if "embeddings_imagen" in combinado:
        return "texto-imagen"
    if "embeddings_resenas" in combinado:
        return "resenas"
    if "where" in combinado and any(
        t in combinado for t in ("juegos_plataforma", "plataformas", "horas_historia_principal", "precio_tienda")
    ):
        return "hibrida"
    return "texto-texto"


def _registrar_auditoria_consulta(
    id_usuario: int,
    texto_pregunta: str,
    tipo_consulta: str,
    estrategia_chunking: str,
    top_k: int,
    sql_generado: str | None,
    respuesta_generada: str,
    cache_vectores: dict[tuple[str, int], list[float]],
) -> int | None:
    """Guarda el turno del chatbot en consultas y query_embeddings para trazabilidad y RAGAS."""
    conn, cur = _asegurar_conexion()
    try:
        cur.execute("SELECT id_usuario FROM usuarios WHERE id_usuario = %s;", (id_usuario,))
        if cur.fetchone() is None:
            cur.execute("SELECT id_usuario FROM usuarios ORDER BY id_usuario LIMIT 1;")
            fila = cur.fetchone()
            if fila is None:
                conn.rollback()
                return None
            id_usuario = fila[0]

        estrategia_valida = (
            estrategia_chunking
            if estrategia_chunking in ("fixed-size", "sentence-aware", "semantic", "ninguna")
            else "semantic"
        )
        cur.execute(
            """
            INSERT INTO consultas (
                id_usuario, texto_pregunta, tipo_consulta, estrategia_chunking,
                top_k, sql_generado, respuesta_generada
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id_consulta;
            """,
            (
                id_usuario,
                texto_pregunta,
                tipo_consulta,
                estrategia_valida,
                top_k,
                sql_generado,
                respuesta_generada,
            ),
        )
        id_consulta = cur.fetchone()[0]

        vec_384 = next((v for (_, d), v in cache_vectores.items() if d == 384), None)
        vec_512 = next((v for (_, d), v in cache_vectores.items() if d == 512), None)
        if vec_384 is not None or vec_512 is not None:
            cur.execute(
                """
                INSERT INTO query_embeddings (
                    id_consulta, vector_texto, modelo_texto, vector_clip, modelo_clip
                )
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    id_consulta,
                    str(vec_384) if vec_384 is not None else None,
                    obtener_nombre_modelo_texto() if vec_384 is not None else None,
                    str(vec_512) if vec_512 is not None else None,
                    MODELO_CLIP_TEXTO_MULTILINGUE if vec_512 is not None else None,
                ),
            )

        conn.commit()
        return id_consulta
    except psycopg2.Error:
        conn.rollback()
        return None


def buscar_por_mensaje(
    contexto: str,
    id_usuario: int = 1,
    estrategia_chunking: str = "semantic",
    top_k: int = 5,
    modelo: str | None = None,
    max_pasos: int = 6,
    guardar_auditoria: bool = True,
) -> dict[str, Any]:
    """
    Responde preguntas en lenguaje natural sobre PlayScope usando SQL clásico, búsqueda vectorial
    (texto 384d / CLIP 512d) o consultas híbridas, y registra la auditoría en PostgreSQL.
    """
    if not contexto or not contexto.strip():
        return {
            "respuesta": "Por favor escribe una pregunta para consultar PlayScope.",
            "tipo_consulta": "sql",
            "sql_ejecutados": [],
            "id_consulta": None,
        }

    client = _get_client()
    modelo_usar = modelo or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    esquema_bd = _obtener_esquema_bd()
    cache_vectores: dict[tuple[str, int], list[float]] = {}
    sqls_ejecutados: list[str] = []

    system_instruction = (
        "Eres el asistente conversacional oficial de PlayScope, un sistema híbrido relacional-vectorial "
        "sobre videojuegos en PostgreSQL + pgvector. Responde siempre en español, de forma clara, "
        "natural y basada ÚNICAMENTE en los resultados obtenidos mediante ejecutar_sql.\n\n"
        "Reglas estrictas:\n"
        "1. Nunca inventes videojuegos, precios, plataformas, reseñas ni cifras que no estén en la BD.\n"
        "2. Elige la estrategia óptima:\n"
        "   - Consultas estructuradas/conteos/filtros exactos: usa SQL clásico (SELECT, JOIN, WHERE, GROUP BY).\n"
        "   - Consultas semánticas sobre historia/mecánicas/similares: usa embeddings_texto con "
        f"estrategia_chunking = '{estrategia_chunking}' y ordena por vector_embedding <=> "
        "{{EMBEDDING:concepto|384}}::vector LIMIT "
        f"{top_k}.\n"
        "   - Consultas sobre opiniones de la comunidad (optimización, bugs, música, dificultad): consulta "
        "embeddings_resenas con {{EMBEDDING:concepto|384}}::vector y haz JOIN con resenas y juegos.\n"
        "   - Consultas visuales sobre portadas/carátulas/estética (RF-03): consulta embeddings_imagen "
        "con {{EMBEDDING:descripcion visual|512}}::vector (512d CLIP) y haz JOIN con imagenes, documentos y juegos.\n"
        "   - Consultas híbridas: combina filtros SQL (juegos_plataforma.precio_tienda, plataformas, "
        "juegos.horas_historia_principal, generos) con ordenamiento por distancia coseno <=>.\n"
        "3. Nunca selecciones columnas de tipo vector en el SELECT.\n"
        "4. Si una consulta falla por sintaxis o nombre de columna, corrígela según el esquema y reintenta.\n"
        "5. No muestres código SQL en la respuesta final salvo que el usuario lo pida explícitamente."
    )

    contents: list[Any] = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=(
                        f"Esquema actual de PlayScope:\n{esquema_bd}\n\n"
                        f"Pregunta del usuario:\n{contexto.strip()}"
                    )
                )
            ],
        )
    ]

    config_con_tools = types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=[_HERRAMIENTA_SQL],
        temperature=0.0,
    )

    respuesta_texto = ""
    for _ in range(max_pasos):
        response = client.models.generate_content(
            model=modelo_usar,
            contents=contents,
            config=config_con_tools,
        )

        function_calls = response.function_calls or []
        if not function_calls:
            respuesta_texto = (response.text or "").strip()
            break

        candidate_content = (
            response.candidates[0].content
            if response.candidates and response.candidates[0].content is not None
            else types.Content(
                role="model",
                parts=[types.Part(function_call=fc) for fc in function_calls],
            )
        )
        contents.append(candidate_content)

        partes_respuesta = []
        for fc in function_calls:
            if fc.name == "ejecutar_sql":
                sql_arg = (fc.args or {}).get("sql", "")
                if sql_arg:
                    sqls_ejecutados.append(sql_arg.strip())
                resultado = _ejecutar_sql_lectura(sql_arg, cache_vectores)
            else:
                resultado = {"error": f"Herramienta no soportada: {fc.name}"}

            partes_respuesta.append(
                types.Part.from_function_response(name=fc.name, response=resultado)
            )
        contents.append(types.Content(role="user", parts=partes_respuesta))

    if not respuesta_texto:
        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(
                        text="Con los datos obtenidos hasta ahora, redacta la respuesta final en español sin inventar información."
                    )
                ],
            )
        )
        respuesta_final = client.models.generate_content(
            model=modelo_usar,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.0,
            ),
        )
        respuesta_texto = (respuesta_final.text or "").strip() or (
            "No fue posible generar una respuesta con la información disponible."
        )

    tipo_consulta = _inferir_tipo_consulta(sqls_ejecutados)
    id_consulta = None
    if guardar_auditoria:
        id_consulta = _registrar_auditoria_consulta(
            id_usuario=id_usuario,
            texto_pregunta=contexto.strip(),
            tipo_consulta=tipo_consulta,
            estrategia_chunking=estrategia_chunking if tipo_consulta in ("texto-texto", "hibrida") else "ninguna",
            top_k=top_k,
            sql_generado="\n---\n".join(sqls_ejecutados) if sqls_ejecutados else None,
            respuesta_generada=respuesta_texto,
            cache_vectores=cache_vectores,
        )

    return {
        "id_consulta": id_consulta,
        "tipo_consulta": tipo_consulta,
        "respuesta": respuesta_texto,
        "sql_ejecutados": sqls_ejecutados,
    }


def buscar_imagenes_por_texto(descripcion_visual: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Búsqueda directa texto -> imagen usando el codificador CLIP multilingüe (512d, RF-03)."""
    vector_clip = crear_vector_texto_clip(descripcion_visual)
    conn, cur = _asegurar_conexion()
    try:
        cur.execute("SET TRANSACTION READ ONLY;")
        cur.execute(
            """
            SELECT j.titulo, img.ruta_archivo, img.tipo_imagen, img.descripcion,
                   ROUND((1 - (ei.vector_embedding <=> %s::vector(512)))::numeric, 4) AS similitud_clip
            FROM embeddings_imagen ei
            JOIN imagenes img ON img.id_img = ei.id_img
            JOIN documentos doc ON doc.id_doc = img.id_doc
            JOIN juegos j ON j.id_juego = doc.id_juego
            ORDER BY ei.vector_embedding <=> %s::vector(512)
            LIMIT %s;
            """,
            (str(vector_clip), str(vector_clip), top_k),
        )
        filas = cur.fetchall()
        conn.rollback()
        return [
            {
                "titulo": r[0],
                "ruta_archivo": r[1],
                "tipo_imagen": r[2],
                "descripcion": r[3],
                "similitud_clip": float(r[4]),
            }
            for r in filas
        ]
    except psycopg2.Error:
        conn.rollback()
        raise
