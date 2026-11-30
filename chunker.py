def chunk_pages(pages, size=800, overlap=150):
    chunks = []
    for p in pages:
        text = " ".join(p["text"].split())  # cleans extra spaces/newlines
        start = 0
        while start < len(text):
            piece = text[start:start + size]
            if piece.strip():
                chunks.append({"text": piece, "page": p["page"]})
            start += size - overlap
    return chunks