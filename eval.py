from src.loader import load_pdf
from src.chunker import chunk_pages
from src.store import build_index, retrieve
from src.qa import answer

tests = [
    ("What dataset was used?", "ImageNet"),
    # add 15-20 more (question, keyword that must appear)
]

for size, overlap in [(500, 100), (800, 150), (1200, 200)]:
    chunks = chunk_pages(load_pdf("paper.pdf"), size, overlap)
    col = build_index(chunks, f"t{size}")
    ok = sum(kw.lower() in answer(q, retrieve(col, q), []).lower() for q, kw in tests)
    print(size, overlap, f"{ok}/{len(tests)}")