
def map_evidence(chunks):
    mapped = []

    for idx, chunk in enumerate(chunks):
        mapped.append({
            "chunk_id": idx,
            "evidence": chunk
        })

    return mapped
