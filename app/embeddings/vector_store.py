
import chromadb
from app.embeddings.embedder import generate_embedding

client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection("legal_docs")

def store_chunks(chunks):
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for chunk in chunks:
        ids.append(chunk["chunk_id"])
        embeddings.append(generate_embedding(chunk["text"]))
        documents.append(chunk["text"])
        metadatas.append(chunk["metadata"])

    if ids:
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
