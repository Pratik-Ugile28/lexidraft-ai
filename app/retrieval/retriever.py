
from app.embeddings.embedder import generate_embedding
from config import TOP_K

def _get_collection():
    try:
        import chromadb
    except ModuleNotFoundError:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=500,
            detail="The chromadb package is not installed. Install requirements and retry."
        )

    client = chromadb.PersistentClient(path="chroma_db")
    return client.get_or_create_collection("legal_docs")

def _distance_to_score(distance):
    # Convert distance to similarity-like score in [0, 1]
    return round(max(0.0, 1.0 - float(distance)), 3)


def retrieve_chunks(query, source_document=None):
    embedding = generate_embedding(query)

    collection = _get_collection()
    query_kwargs = {
        "query_embeddings": [embedding],
        "n_results": TOP_K,
        "include": ['documents', 'metadatas', 'distances'],
    }
    if source_document and source_document.strip():
        query_kwargs["where"] = {"source_document": source_document.strip()}

    results = collection.query(**query_kwargs)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    evidence = []
    for idx, doc in enumerate(documents):
        metadata = metadatas[idx] if idx < len(metadatas) else {}
        distance = distances[idx] if idx < len(distances) else 0.0
        evidence.append({
            "chunk": doc,
            "score": _distance_to_score(distance),
            "page": metadata.get("page_number"),
            "source_document": metadata.get("source_document"),
            "chunk_id": metadata.get("chunk_id")
        })

    return evidence
