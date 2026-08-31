# IEEE 802.11 Spec RAG

Retrieval (and optional local generation) over an IEEE 802.11 spec PDF, or
any technical PDF you point it at.

- **API**: FastAPI
- **Storage + vector search**: Postgres + pgvector (`pgvector/pgvector:pg16`)
- **DB driver**: asyncpg
- **PDF extraction**: pypdf
- **Embeddings**: [fastembed](https://github.com/qdrant/fastembed) running
  `BAAI/bge-small-en-v1.5` locally (free, CPU-only, no API key, no PyTorch)
- **Optional generation**: a local [Ollama](https://ollama.com) model
  (`llama3.2:3b` by default) — also free, also no API key
- **UI**: a minimal React (Vite) frontend in `frontend/` for ingesting,
  querying, and asking — see [Web UI](#web-ui)

## Getting a spec PDF

The full IEEE 802.11 standard is copyrighted by IEEE-SA and not bundled here.
Get a legal copy via IEEE's free **Get 802** program:
<https://ieeexplore.ieee.org/browse/standards/get-program/page> (search for
802.11), which lets you download active 802 standards at no cost six months
after publication. Drop the PDF into `data/pdfs/`.

## Quickstart

```bash
docker compose up --build -d
```

This starts four containers: `db` (Postgres + pgvector), `api` (FastAPI),
`ollama` (local model runtime), and `web` (the React UI, served by nginx).
Wait for `db` to report healthy, then:

```bash
curl http://localhost:8000/health
```

Or just open <http://localhost:5173> for the UI.

### Ingest a PDF

Paths are relative to the API container's working directory (`/app`), which
is where `./data` is mounted, so a file at `data/pdfs/foo.pdf` on your host
is `data/pdfs/foo.pdf` inside the container too.

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"path": "data/pdfs/802.11-2020.pdf", "title": "IEEE 802.11-2020"}'
```

For a large spec (thousands of pages), prefer the CLI instead — it talks to
Postgres directly and has no HTTP timeout:

```bash
docker compose exec api python -m scripts.ingest_cli data/pdfs/802.11-2020.pdf
```

### Query (retrieval only)

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the maximum PPDU duration in 802.11ax?", "top_k": 5}'
```

Returns ranked chunks with `filename`, `page_start`/`page_end`, and a cosine
similarity `score` — no LLM involved, so this always works once a document
is ingested.

### Ask (retrieval + local generation)

`/ask` needs a one-time model pull before its first use:

```bash
docker compose exec ollama ollama pull llama3.2:3b
```

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the maximum PPDU duration in 802.11ax?", "top_k": 5}'
```

Returns `{"answer": "...", "sources": [...]}` — the answer is generated
only from the retrieved chunks, with inline `[1]`, `[2]` citations back to
`sources`. If Ollama isn't reachable or the model hasn't been pulled yet,
this returns a `503` with a message telling you what to run; `/query` keeps
working regardless.

### Other endpoints

- `GET /documents` — list ingested documents and their chunk counts
- `DELETE /documents/{id}` — remove a document and its chunks

## Web UI

A minimal React (Vite, plain JS) frontend lives in `frontend/` — it covers
everything the API does: ingest a path, list/delete documents, and run
`/query` or `/ask` from a browser.

**Via Docker Compose** (already included in the quickstart above): open
<http://localhost:5173> (or `$WEB_PORT`) once `docker compose up` is running.

**Standalone, for frontend development:**

```bash
cd frontend
npm install
npm run dev
```

Opens on <http://localhost:5173> and talks to the API at
`VITE_API_BASE_URL` (see `frontend/.env.example`; defaults to
`http://localhost:8000`, so it needs the `api` container — or a locally
run one — already up).

## Configuration

Environment variables (see `.env.example`; `docker-compose.yml` sets the
in-container values directly):

| Variable | Default | Notes |
|---|---|---|
| `DATABASE_URL` | `postgresql://rag:rag@localhost:5432/ragdb` | asyncpg DSN |
| `EMBEDDING_MODEL` | `BAAI/bge-small-en-v1.5` | Changing this requires updating `VECTOR(384)` in `sql/init.sql` to match the new model's dimension |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `1000` / `150` | Characters |
| `PDF_DIR` | `data/pdfs` | Informational; ingest paths are passed explicitly |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | `http://ollama:11434` inside Docker Compose |
| `OLLAMA_MODEL` | `llama3.2:3b` | Must be pulled once via `ollama pull` |
| `DB_PORT` / `OLLAMA_PORT` / `API_PORT` / `WEB_PORT` | `5432` / `11434` / `8000` / `5173` | Host-side port overrides for `docker compose up`, in case of local collisions |

## Performance notes

Both embedding and generation run on CPU by default. Embedding ~4,000 pages
of a full spec will take a while (fastembed does roughly hundreds of chunks
per minute on CPU) — this is why ingestion has a dedicated CLI path instead
of relying on an HTTP request. `/ask` generation latency depends on the
Ollama model and machine; `llama3.2:3b` is chosen as a reasonable CPU-only
default. Swap `OLLAMA_MODEL` for a smaller (`llama3.2:1b`) or larger model
depending on your hardware and quality needs.

## Development

```bash
pip install -r requirements-dev.txt
pytest tests/
```

- `tests/test_chunking.py` — pure unit tests, no external services
- `tests/test_integration.py` — spins up a real `pgvector/pgvector:pg16`
  container via `testcontainers`, generates a small fixture PDF with
  `fpdf2`, ingests it, and asserts `/query` retrieves the correct page.
  Requires Docker to be running locally.

CI (`.github/workflows/ci.yml`) runs the full test suite and builds the
Docker image on every push/PR to `main`.

## Extending

`/ask`'s Ollama integration (`app/generation.py`) is intentionally thin —
swap in a different local model, or a hosted API, by changing
`generate_answer()`; the retrieval and citation-prompt-building logic is
reusable regardless of which generator you call.
