from fastembed import TextEmbedding

from app.config import get_settings


class EmbeddingModel:
    """Wraps fastembed, distinguishing document vs. query embedding (BGE needs an
    asymmetric prompt prefix on the query side, which fastembed's query_embed applies)."""

    def __init__(self, model_name: str | None = None):
        settings = get_settings()
        self._model = TextEmbedding(model_name=model_name or settings.embedding_model)

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [vector.tolist() for vector in self._model.embed(texts)]

    def embed_query(self, text: str) -> list[float]:
        return next(iter(self._model.query_embed([text]))).tolist()
