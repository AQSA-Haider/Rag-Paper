from sentence_transformers import SentenceTransformer
import chromadb

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.Client()

def build_index(chunks, name):
    col = client.create_collection(name=name)
    embs = model.encode([c["text"] for c in chunks]).tolist()
    col.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=[c["text"] for c in chunks],
        embeddings=embs,
        metadatas=[{"page": c["page"]} for c in chunks],
    )
    return col

def retrieve(col, question, k=5):
    emb = model.encode([question]).tolist()
    r = col.query(query_embeddings=emb, n_results=k)
    return list(zip(r["documents"][0], r["metadatas"][0]))