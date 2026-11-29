"""Sentence embeddings (SRDS Table 5.4: EmbeddingService) with all-MiniLM-L6-v2 on CPU.

Vectors are L2-normalised, so cosine similarity is a plain dot product.
Loading the model takes ~40 s on the dev machine (mostly importing PyTorch), so create one instance and share it.
- The model is loaded from the local Hugging Face cache first (no online update check); it is only
  downloaded when it isn't there yet.
- `encode_cached` stores the vectors for fixed lists (skills, aliases, resources) in `cache_dir`, so later
  starts read them from disk instead of recomputing them. The file name is a hash of the model and the texts,
  so changed seed data simply produces a new file.
"""

import hashlib
import logging
import time
from pathlib import Path

import numpy as np

logger = logging.getLogger("skillforge")


class EmbeddingService:
    def __init__(self, model_name: str, cache_dir: str | Path | None = None) -> None:
        from sentence_transformers import SentenceTransformer  # heavy import, kept local

        started = time.perf_counter()
        self.model_name = model_name
        self.cache_dir = Path(cache_dir) if cache_dir else None
        try:
            self._model = SentenceTransformer(model_name, device="cpu", local_files_only=True)
        except Exception:  # noqa: BLE001  (not downloaded yet, or an older library): fall back to the hub
            self._model = SentenceTransformer(model_name, device="cpu")
        get_dim = getattr(self._model, "get_embedding_dimension", None) or self._model.get_sentence_embedding_dimension
        self.dimension = int(get_dim() or 0)
        logger.info("Loaded embedding model %s in %.1fs", model_name, time.perf_counter() - started)

    def encode_cached(self, texts: list[str]) -> np.ndarray:
        """Like encode(), but reuses vectors saved on disk for exactly these texts (when cache_dir is set)."""
        if self.cache_dir is None or not texts:
            return self.encode(texts)
        key = hashlib.sha256(("\x1f".join([self.model_name, *texts])).encode("utf-8")).hexdigest()[:32]
        path = self.cache_dir / f"emb_{key}.npy"
        if path.exists():
            try:
                vectors = np.load(path)
                if vectors.shape == (len(texts), self.dimension):
                    return vectors.astype(np.float32, copy=False)
            except (OSError, ValueError):
                pass  # unreadable cache file: recompute below
        vectors = self.encode(texts)
        try:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            np.save(path, vectors)
        except OSError:
            logger.warning("Could not save embedding cache to %s", path)
        return vectors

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
