-- =============================================================================
-- PLAYSCOPE - SISTEMA HÍBRIDO RELACIONAL-VECTORIAL Y CHATBOT RAG (25 TABLAS)
-- =============================================================================
CREATE EXTENSION IF NOT EXISTS vector;

DROP TABLE IF EXISTS evaluaciones CASCADE;
DROP TABLE IF EXISTS relevancia_ground_truth CASCADE;
DROP TABLE IF EXISTS resultados CASCADE;
DROP TABLE IF EXISTS query_embeddings CASCADE;
DROP TABLE IF EXISTS consultas CASCADE;
DROP TABLE IF EXISTS embeddings_resenas CASCADE;
DROP TABLE IF EXISTS embeddings_imagen CASCADE;
DROP TABLE IF EXISTS embeddings_texto CASCADE;
DROP TABLE IF EXISTS imagenes CASCADE;
DROP TABLE IF EXISTS documentos CASCADE;
DROP TABLE IF EXISTS recomendaciones CASCADE;
DROP TABLE IF EXISTS favoritos CASCADE;
DROP TABLE IF EXISTS resenas CASCADE;
DROP TABLE IF EXISTS juegos_modos_juego CASCADE;
DROP TABLE IF EXISTS juegos_plataforma CASCADE;
DROP TABLE IF EXISTS generos_juego CASCADE;
DROP TABLE IF EXISTS participaciones CASCADE;
DROP TABLE IF EXISTS juegos CASCADE;
DROP TABLE IF EXISTS preguntas_benchmark CASCADE;
DROP TABLE IF EXISTS personajes CASCADE;
DROP TABLE IF EXISTS generos CASCADE;
DROP TABLE IF EXISTS modos_juego CASCADE;
DROP TABLE IF EXISTS plataformas CASCADE;
DROP TABLE IF EXISTS desarrolladoras CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- 1. TABLAS MAESTRAS (NIVEL 0)
CREATE TABLE usuarios (
    id_usuario SERIAL PRIMARY KEY,
    nombre_usuario VARCHAR(100) NOT NULL,
    correo_usuario VARCHAR(150) NOT NULL UNIQUE,
    fecha_registro TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(20) NOT NULL DEFAULT 'Activo'
        CHECK (estado IN ('Activo', 'Inactivo', 'Suspendido'))
);

CREATE TABLE desarrolladoras (
    id_desarrolladora SERIAL PRIMARY KEY,
    nombre_desarrolladora VARCHAR(150) NOT NULL UNIQUE,
    pais_desarrolladora VARCHAR(100)
);

CREATE TABLE plataformas (
    id_plataforma SERIAL PRIMARY KEY,
    nombre_plataforma VARCHAR(100) NOT NULL UNIQUE,
    fabricante_plataforma VARCHAR(100) NOT NULL
);

CREATE TABLE modos_juego (
    id_modo SERIAL PRIMARY KEY,
    nombre_modo VARCHAR(80) NOT NULL UNIQUE,
    requiere_conexion BOOLEAN NOT NULL DEFAULT FALSE,
    descripcion_modo TEXT
);

CREATE TABLE generos (
    id_genero SERIAL PRIMARY KEY,
    nombre_genero VARCHAR(80) NOT NULL UNIQUE,
    descripcion_genero TEXT
);

CREATE TABLE personajes (
    id_personaje SERIAL PRIMARY KEY,
    nombre_personaje VARCHAR(120) NOT NULL,
    biografia TEXT
);

CREATE TABLE preguntas_benchmark (
    id_pregunta SERIAL PRIMARY KEY,
    texto_pregunta TEXT NOT NULL,
    ground_truth TEXT NOT NULL,
    tipo_consulta VARCHAR(30) NOT NULL
        CHECK (tipo_consulta IN ('texto-texto', 'texto-imagen', 'hibrida', 'resenas')),
    idioma VARCHAR(10) NOT NULL DEFAULT 'es' CHECK (idioma IN ('es', 'en'))
);

-- 2. CATÁLOGO PRINCIPAL Y ENTIDADES ASOCIATIVAS DEL DOMINIO
CREATE TABLE juegos (
    id_juego SERIAL PRIMARY KEY,
    id_desarrolladora INT NOT NULL REFERENCES desarrolladoras(id_desarrolladora) ON DELETE RESTRICT,
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT NOT NULL,
    clasificacion_edad VARCHAR(20),
    horas_historia_principal DECIMAL(5,1) NOT NULL DEFAULT 0.0 CHECK (horas_historia_principal >= 0),
    horas_extras DECIMAL(5,1) NOT NULL DEFAULT 0.0 CHECK (horas_extras >= 0),
    horas_completista100 DECIMAL(5,1) NOT NULL DEFAULT 0.0 CHECK (horas_completista100 >= 0)
);

CREATE TABLE participaciones (
    id_participacion SERIAL PRIMARY KEY,
    id_personaje INT NOT NULL REFERENCES personajes(id_personaje) ON DELETE CASCADE,
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    papel_personaje VARCHAR(60) NOT NULL,
    es_jugable BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (id_personaje, id_juego)
);

CREATE TABLE generos_juego (
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    id_genero INT NOT NULL REFERENCES generos(id_genero) ON DELETE RESTRICT,
    es_principal BOOLEAN NOT NULL DEFAULT FALSE,
    orden_prioridad SMALLINT NOT NULL DEFAULT 1 CHECK (orden_prioridad >= 1),
    peso_relevancia DECIMAL(3,2) NOT NULL DEFAULT 1.00 CHECK (peso_relevancia BETWEEN 0.00 AND 1.00),
    PRIMARY KEY (id_juego, id_genero)
);

CREATE TABLE juegos_plataforma (
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    id_plataforma INT NOT NULL REFERENCES plataformas(id_plataforma) ON DELETE RESTRICT,
    peso_gb DECIMAL(6,2) NOT NULL CHECK (peso_gb > 0),
    fecha_lanzamiento DATE NOT NULL,
    precio_tienda DECIMAL(10,2) NOT NULL DEFAULT 0.00 CHECK (precio_tienda >= 0),
    PRIMARY KEY (id_juego, id_plataforma)
);

CREATE TABLE juegos_modos_juego (
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    id_modo INT NOT NULL REFERENCES modos_juego(id_modo) ON DELETE RESTRICT,
    maximo_jugadores INT NOT NULL DEFAULT 1 CHECK (maximo_jugadores >= 1),
    soporte_pantalla_dividida BOOLEAN NOT NULL DEFAULT FALSE,
    permite_crossplay BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (id_juego, id_modo)
);

-- 3. COMUNIDAD Y SOCIAL
CREATE TABLE resenas (
    id_resena SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    calificacion SMALLINT NOT NULL CHECK (calificacion BETWEEN 1 AND 5),
    contenido_resena TEXT NOT NULL,
    fecha_resena TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    horas_jugadas DECIMAL(6,1) NOT NULL DEFAULT 0.0 CHECK (horas_jugadas >= 0),
    UNIQUE (id_usuario, id_juego)
);

CREATE TABLE favoritos (
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    fecha_agregado TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    nota_personal VARCHAR(200),
    PRIMARY KEY (id_usuario, id_juego)
);

CREATE TABLE recomendaciones (
    id_recomendacion SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    id_juego INT NOT NULL REFERENCES juegos(id_juego) ON DELETE CASCADE,
    score_afinidad DECIMAL(4,3) NOT NULL CHECK (score_afinidad BETWEEN 0.000 AND 1.000),
    motivo VARCHAR(255),
    fecha_generada TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 4. NÚCLEO DOCUMENTAL Y MULTIMEDIA
CREATE TABLE documentos (
    id_doc SERIAL PRIMARY KEY,
    id_juego INT NOT NULL UNIQUE REFERENCES juegos(id_juego) ON DELETE CASCADE,
    titulo VARCHAR(200) NOT NULL,
    idioma VARCHAR(10) NOT NULL DEFAULT 'en' CHECK (idioma IN ('es', 'en')),
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    fuente VARCHAR(100) NOT NULL,
    contenido_texto TEXT NOT NULL
);

CREATE TABLE imagenes (
    id_img SERIAL PRIMARY KEY,
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    ruta_archivo VARCHAR(255) NOT NULL,
    descripcion TEXT,
    tipo_imagen VARCHAR(50) NOT NULL DEFAULT 'Portada',
    formato VARCHAR(10) NOT NULL DEFAULT 'JPEG'
);

-- 5. TABLAS VECTORIALES DE CONTENIDO (PGVECTOR)
CREATE TABLE embeddings_texto (
    id_embedding_texto SERIAL PRIMARY KEY,
    id_doc INT NOT NULL REFERENCES documentos(id_doc) ON DELETE CASCADE,
    chunk_id INT NOT NULL CHECK (chunk_id >= 0),
    estrategia_chunking VARCHAR(20) NOT NULL
        CHECK (estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic')),
    chunk_texto TEXT NOT NULL,
    vector_embedding VECTOR(384) NOT NULL,
    modelo VARCHAR(120) NOT NULL DEFAULT 'gemini-embedding-001',
    UNIQUE (id_doc, estrategia_chunking, chunk_id)
);

CREATE TABLE embeddings_imagen (
    id_embedding_imagen SERIAL PRIMARY KEY,
    id_img INT NOT NULL UNIQUE REFERENCES imagenes(id_img) ON DELETE CASCADE,
    vector_embedding VECTOR(512) NOT NULL,
    vector_descripcion VECTOR(512),
    modelo_imagen VARCHAR(120) NOT NULL DEFAULT 'openai/clip-vit-base-patch32',
    modelo_texto_clip VARCHAR(120) DEFAULT 'sentence-transformers/clip-ViT-B-32-multilingual-v1'
);

CREATE TABLE embeddings_resenas (
    id_embedding_resena SERIAL PRIMARY KEY,
    id_resena INT NOT NULL UNIQUE REFERENCES resenas(id_resena) ON DELETE CASCADE,
    vector_embedding VECTOR(384) NOT NULL,
    modelo VARCHAR(120) NOT NULL DEFAULT 'gemini-embedding-001'
);

-- 6. CONSULTAS (CON AUDITORÍA DEL CHATBOT), VECTORES, RESULTADOS Y EVALUACIÓN
CREATE TABLE consultas (
    id_consulta SERIAL PRIMARY KEY,
    id_usuario INT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    id_pregunta INT REFERENCES preguntas_benchmark(id_pregunta) ON DELETE SET NULL,
    texto_pregunta TEXT NOT NULL,
    tipo_consulta VARCHAR(20) NOT NULL DEFAULT 'hibrida'
        CHECK (tipo_consulta IN ('sql', 'texto-texto', 'texto-imagen', 'hibrida', 'resenas')),
    estrategia_chunking VARCHAR(20) NOT NULL DEFAULT 'semantic'
        CHECK (estrategia_chunking IN ('fixed-size', 'sentence-aware', 'semantic', 'ninguna')),
    top_k SMALLINT NOT NULL DEFAULT 5 CHECK (top_k >= 1),
    sql_generado TEXT,
    respuesta_generada TEXT,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE query_embeddings (
    id_query_embedding SERIAL PRIMARY KEY,
    id_consulta INT NOT NULL UNIQUE REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    vector_texto VECTOR(384),
    modelo_texto VARCHAR(120) DEFAULT 'gemini-embedding-001',
    vector_clip VECTOR(512),
    modelo_clip VARCHAR(120) DEFAULT 'sentence-transformers/clip-ViT-B-32-multilingual-v1',
    CONSTRAINT chk_query_vector_presente CHECK (vector_texto IS NOT NULL OR vector_clip IS NOT NULL)
);

CREATE TABLE resultados (
    id_resultado SERIAL PRIMARY KEY,
    id_consulta INT NOT NULL REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    id_embedding_texto INT REFERENCES embeddings_texto(id_embedding_texto) ON DELETE SET NULL,
    id_embedding_imagen INT REFERENCES embeddings_imagen(id_embedding_imagen) ON DELETE SET NULL,
    id_embedding_resena INT REFERENCES embeddings_resenas(id_embedding_resena) ON DELETE SET NULL,
    score_similitud DECIMAL(5,4) NOT NULL CHECK (score_similitud BETWEEN -1.0000 AND 1.0000),
    orden_ranking INT NOT NULL DEFAULT 1 CHECK (orden_ranking >= 1),
    CONSTRAINT chk_resultado_origen_unico CHECK (
        (id_embedding_texto IS NOT NULL)::INT +
        (id_embedding_imagen IS NOT NULL)::INT +
        (id_embedding_resena IS NOT NULL)::INT = 1
    )
);

CREATE TABLE relevancia_ground_truth (
    id_relevancia SERIAL PRIMARY KEY,
    id_pregunta INT NOT NULL REFERENCES preguntas_benchmark(id_pregunta) ON DELETE CASCADE,
    id_embedding_texto INT REFERENCES embeddings_texto(id_embedding_texto) ON DELETE CASCADE,
    id_embedding_imagen INT REFERENCES embeddings_imagen(id_embedding_imagen) ON DELETE CASCADE,
    id_embedding_resena INT REFERENCES embeddings_resenas(id_embedding_resena) ON DELETE CASCADE,
    es_relevante BOOLEAN NOT NULL DEFAULT TRUE,
    grado_relevancia SMALLINT NOT NULL DEFAULT 1 CHECK (grado_relevancia BETWEEN 0 AND 3),
    CONSTRAINT chk_relevancia_origen_unico CHECK (
        (id_embedding_texto IS NOT NULL)::INT +
        (id_embedding_imagen IS NOT NULL)::INT +
        (id_embedding_resena IS NOT NULL)::INT = 1
    )
);

CREATE TABLE evaluaciones (
    id_eval SERIAL PRIMARY KEY,
    id_consulta INT NOT NULL UNIQUE REFERENCES consultas(id_consulta) ON DELETE CASCADE,
    faithfulness DECIMAL(4,3) NOT NULL CHECK (faithfulness BETWEEN 0.000 AND 1.000),
    answer_relevancy DECIMAL(4,3) NOT NULL CHECK (answer_relevancy BETWEEN 0.000 AND 1.000),
    context_recall DECIMAL(4,3) NOT NULL CHECK (context_recall BETWEEN 0.000 AND 1.000),
    hit_rate DECIMAL(4,3) CHECK (hit_rate BETWEEN 0.000 AND 1.000),
    mrr DECIMAL(4,3) CHECK (mrr BETWEEN 0.000 AND 1.000),
    modelo_eval VARCHAR(100) NOT NULL,
    fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 7. ÍNDICES VECTORIALES (HNSW - DISTANCIA COSENO) Y RELACIONALES (B-TREE)
CREATE INDEX idx_embeddings_texto_hnsw ON embeddings_texto USING hnsw (vector_embedding vector_cosine_ops);
CREATE INDEX idx_embeddings_imagen_hnsw ON embeddings_imagen USING hnsw (vector_embedding vector_cosine_ops);
CREATE INDEX idx_embeddings_imagen_desc_hnsw ON embeddings_imagen USING hnsw (vector_descripcion vector_cosine_ops);
CREATE INDEX idx_embeddings_resenas_hnsw ON embeddings_resenas USING hnsw (vector_embedding vector_cosine_ops);

CREATE INDEX idx_juegos_plataforma_precio ON juegos_plataforma(precio_tienda);
CREATE INDEX idx_juegos_plataforma_fecha ON juegos_plataforma(fecha_lanzamiento);
CREATE INDEX idx_juegos_horas_historia ON juegos(horas_historia_principal);
CREATE INDEX idx_embeddings_texto_estrategia ON embeddings_texto(estrategia_chunking);
CREATE INDEX idx_consultas_estrategia ON consultas(estrategia_chunking);
CREATE INDEX idx_resultados_consulta ON resultados(id_consulta);
CREATE INDEX idx_relevancia_pregunta ON relevancia_ground_truth(id_pregunta);
