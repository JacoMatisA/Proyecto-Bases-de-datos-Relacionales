# PlayScope — Sistema Híbrido Relacional-Vectorial y Chatbot RAG

Proyecto final de **Bases de Datos Relacionales** (Universidad de Caldas).
Integrantes: **Juan David Guerrero Hernández (64039)** y **Jacobo Matis Aguirre (62721)**.

## Estructura del repositorio

- `schema.sql`: Esquema completo de **25 tablas en 3FN** + extensión `pgvector` + índices HNSW y B-Tree.
- `docker-compose.yml`: Arranque reproducible de PostgreSQL 16 + `pgvector`.
- `main.py`: API REST con **FastAPI** (`GET /health`, `POST /chat`, `POST /buscar/imagen`, `GET /metricas/chunking`).
- `Functions/`:
  - `Conexion_Bases_De_Datos.py`: Agente conversacional híbrido (Gemini Function Calling + validación SQL solo lectura + enrutamiento 384d texto / 512d CLIP + auditoría en `consultas`).
  - `Chunking.py`: Las 3 estrategias obligatorias (`fixed-size`, `sentence-aware`, `semantic`).
  - `Embedding.py`: Vectores de texto (`gemini-embedding-001` 384d o respaldo local `paraphrase-multilingual-MiniLM-L12-v2`) y CLIP (`ViT-B/32` píxeles PIL + texto multilingüe 512d).
  - `OperacionesVectoriales.py`: Producto punto, norma L2, similitud y distancia cosenoidal.
- `scripts/`:
  - `ingesta.py`: Carga el catálogo bilingüe, genera las 3 estrategias de chunking, vectoriza texto/reseñas/imágenes y puebla el benchmark.
  - `consultas_prueba.py`: Ejecuta las consultas clásicas, vectoriales e híbridas con latencia en ms.
  - `evaluacion_ragas.py`: Ejecuta el experimento de chunking y registra `faithfulness`, `answer_relevancy`, `context_recall`, `hit_rate` y `mrr` en `evaluaciones`.
  - `probar_chatbot.py`: Consola interactiva rápida para probar preguntas al chatbot.
- `assets/imagenes/`: 15 portadas `.jpg` listas para vectorizar con PIL + CLIP.
- `docs/`: Informes Word de Entrega 1 (actualizada) y Entrega 2 (Informe Final).

## Cómo ejecutarlo paso a paso

### 1. Levantar la base de datos (Docker o Neon)
Con **Docker** (recomendado):
```bash
docker compose down -v
docker compose up -d
```
*(Si usas **Neon**, pega el contenido de `schema.sql` en el SQL Editor de Neon y ejecútalo).*

### 2. Configurar variables de entorno
Copia `.env.example` como `.env` y coloca tu clave real de Gemini en `API_KEY` (y tu URL de Neon en `API_KEY_DB` si no usas Docker). **Nunca subas `.env` a GitHub.**

### 3. Crear entorno virtual e instalar librerías
```bash
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux / Mac:
# source venv/bin/activate

pip install -r requirements.txt
python -m spacy download es_core_news_sm
python -m spacy download en_core_web_sm
```

### 4. Cargar datos y embeddings
```bash
python scripts/ingesta.py
```

### 5. Ejecutar consultas de prueba y evaluación RAGAS (para llenar las tablas del Informe 2)
```bash
python scripts/consultas_prueba.py
python scripts/evaluacion_ragas.py
```

### 6. Probar el Chatbot en vivo
**Opción A — Navegador (Swagger UI de FastAPI, ideal para la sustentación):**
```bash
uvicorn main:app --reload
```
Abre **http://127.0.0.1:8000/docs**, despliega **`POST /chat`** -> **`Try it out`**, escribe tu pregunta y presiona **`Execute`**.

**Opción B — Consola directa:**
```bash
python scripts/probar_chatbot.py
```
