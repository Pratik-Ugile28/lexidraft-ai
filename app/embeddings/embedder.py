
def _load_model():
    try:
        from sentence_transformers import SentenceTransformer
    except ModuleNotFoundError as exc:
        raise RuntimeError("sentence-transformers is required for embeddings") from exc

    return SentenceTransformer("all-MiniLM-L6-v2")

def generate_embedding(text):
    model = _load_model()
    return model.encode(text).tolist()
