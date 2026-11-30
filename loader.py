import pymupdf as fitz

def load_pdf(path):
    doc = fitz.open(path)
    return [{"page": i + 1, "text": p.get_text()} for i, p in enumerate(doc)]

