from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import create_pool
from app.embeddings import EmbeddingModel
from app.routers import ask, ingest, query


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.pool = await create_pool()
    app.state.embedder = EmbeddingModel()
    yield
    await app.state.pool.close()


app = FastAPI(title="IEEE 802.11 Spec RAG", lifespan=lifespan)

# No auth/cookies in this API, so a permissive origin list is fine — this
# only exists to let the frontend (browser) call the API cross-origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query.router)
app.include_router(ingest.router)
app.include_router(ask.router)
