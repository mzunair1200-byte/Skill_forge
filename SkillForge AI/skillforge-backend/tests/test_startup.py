"""Faster startup: vector cache on disk and background model loading."""

import numpy as np

from app.main import _load_models_in_background, app
from app.nlp.embedding_service import EmbeddingService


def test_encode_cached_reuses_saved_vectors(embedding_service, tmp_path):
    cached = EmbeddingService.__new__(EmbeddingService)  # share the loaded model; only the cache dir differs
    cached.__dict__.update(embedding_service.__dict__)
    cached.cache_dir = tmp_path

    texts = ["Python", "PostgreSQL: relational database"]
    first = cached.encode_cached(texts)
    files = list(tmp_path.glob("emb_*.npy"))
    assert len(files) == 1
    assert np.allclose(first, embedding_service.encode(texts), atol=1e-5)

    # a second call reads the file (prove it by changing the file's contents)
    np.save(files[0], np.ones_like(first))
    assert np.allclose(cached.encode_cached(texts), 1.0)
    # different texts -> different file
    cached.encode_cached(["Docker"])
    assert len(list(tmp_path.glob("emb_*.npy"))) == 2


def test_background_loading_failure_keeps_server_up(monkeypatch):
    def boom(_app):
        raise RuntimeError("model files missing")

    monkeypatch.setattr("app.main.load_models", boom)
    app.state.models_status = "loading"
    _load_models_in_background(app)
    assert app.state.models_status == "failed"
    app.state.models_status = "off"
