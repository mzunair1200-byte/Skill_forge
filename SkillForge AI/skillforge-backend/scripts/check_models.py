"""Phase 0 environment check: load spaCy and the embedding model, compare a few skill pairs."""

import time


def main() -> None:
    t0 = time.perf_counter()
    import spacy

    nlp = spacy.load("en_core_web_sm")
    t_spacy = time.perf_counter() - t0
    doc = nlp("Built REST APIs with FastAPI and PostgreSQL.")
    print(f"spaCy {spacy.__version__} loaded in {t_spacy:.1f}s; noun chunks: {[c.text for c in doc.noun_chunks]}")

    t1 = time.perf_counter()
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
    t_emb = time.perf_counter() - t1
    print(f"Embedding model loaded in {t_emb:.1f}s")

    vecs = model.encode(["PostgreSQL", "MySQL", "Painting"], normalize_embeddings=True)
    sim_db = float(vecs[0] @ vecs[1])
    sim_paint = float(vecs[0] @ vecs[2])
    print(f"cosine(PostgreSQL, MySQL)    = {sim_db:.3f}")
    print(f"cosine(PostgreSQL, Painting) = {sim_paint:.3f}")
    print("OK" if sim_db > sim_paint else "UNEXPECTED: unrelated pair scored higher")


if __name__ == "__main__":
    main()
