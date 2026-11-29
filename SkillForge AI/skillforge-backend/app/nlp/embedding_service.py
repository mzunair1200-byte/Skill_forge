"""Sentence embeddings (SRDS Table 5.4: EmbeddingService) with all-MiniLM-L6-v2 on CPU.

Vectors are L2-normalised, so cosine similarity is a plain dot product.
Loading the model takes ~40 s on the dev machine, so create one instance at startup and share it.
"""

import logging
import time

import numpy as np

logger = logging.getLogger("skillforge")


class EmbeddingService:
    def __init__(self, model_name: str) -> None:
        from sentence_transformers import SentenceTransformer  # heavy import, kept local

        started = time.perf_counter()
        self.model_name = model_name
        self._model = SentenceTransformer(model_name, device="cpu")
        get_dim = getattr(self._model, "get_embedding_dimension", None) or self._model.get_sentence_embedding_dimension
        self.dimension = int(get_dim() or 0)
        logger.info("Loaded embedding model %s in %.1fs", model_name, time.perf_counter() - started)

    def encode(self, texts: list[str]) -> np.ndarray:
        """Shape (len(texts), dimension), float32, unit length. Empty input gives shape (0, dimension)."""
        if not texts:
            return np.zeros((0, self.dimension), dtype=np.float32)
        vectors = self._model.encode(
            texts, batch_size=64, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False
        )
        return vectors.astype(np.float32, copy=False)

    def similarity(self, a: str, b: str) -> float:
        va, vb = self.encode([a, b])
        return float(np.clip(va @ vb, -1.0, 1.0))
