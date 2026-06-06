
def build_citations(chunks):
    citations = []

    for idx, chunk in enumerate(chunks):
        citations.append(f"[Chunk {idx}]")

    return citations
