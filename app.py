import streamlit as st
import tempfile, uuid
from src.loader import load_pdf
from src.chunker import chunk_pages
from src.store import build_index, retrieve
from src.qa import answer

st.set_page_config(page_title="PaperChat", page_icon="📄", layout="wide")

st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 2rem; max-width: 900px;}
.hero {
    padding: 1.6rem 1.8rem; border-radius: 16px; margin-bottom: 1.2rem;
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%);
    color: white;
}
.hero h1 {margin: 0; font-size: 2rem; color: white;}
.hero p {margin: .3rem 0 0 0; opacity: .92;}
[data-testid="stChatMessage"] {
    border-radius: 14px; padding: .8rem 1rem;
    background: rgba(128,128,128,0.08);
    margin-bottom: .6rem;
}
.stButton button {border-radius: 10px;}
.chip {
    display: inline-block; padding: 2px 10px; border-radius: 999px;
    background: rgba(99,102,241,0.15); font-size: .8rem; margin-right: 4px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>📄 PaperChat</h1>
  <p>Upload a research paper and ask anything about it, with page citations.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.header("📂 Document")
    f = st.file_uploader("Upload a PDF", type="pdf")

    if f and st.session_state.get("fname") != f.name:
        with st.spinner("Reading the paper and building the index..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as t:
                t.write(f.read())
            pages = load_pdf(t.name)
            chunks = chunk_pages(pages)
            if not chunks:
                st.error("No text could be extracted from this PDF (it may be scanned). Please upload a text-based PDF.")
                st.stop()
            st.session_state.col = build_index(chunks, "doc" + uuid.uuid4().hex[:10])
            st.session_state.fname = f.name
            st.session_state.n_pages = len(pages)
            st.session_state.n_chunks = len(chunks)
            st.session_state.history = []
            st.session_state.chat = []

    if "col" in st.session_state:
        st.success(f"✅ {st.session_state.fname}")
        c1, c2 = st.columns(2)
        c1.metric("Pages", st.session_state.get("n_pages", "-"))
        c2.metric("Chunks", st.session_state.get("n_chunks", "-"))

        st.divider()
        st.subheader("⚙️ Settings")
        k = st.slider("Number of chunks to use (top-k)", 2, 10, 5)

        if st.button("🗑️ Clear chat", use_container_width=True):
            st.session_state.chat = []
            st.session_state.history = []
            st.rerun()
    else:
        k = 5
        st.info("Please upload a PDF first.")

# ---------- Main ----------
def set_pending(text):
    st.session_state.pending = text

if "col" not in st.session_state:
    st.markdown("### 👈 Upload a PDF from the sidebar to get started")
    st.caption("Tip: text-based PDFs (for example from arXiv) work best.")
    st.stop()

for m in st.session_state.chat:
    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🤖"):
        st.markdown(m["text"])
        if m.get("sources"):
            pages_txt = ", ".join(str(p) for p in sorted({s["page"] for s in m["sources"]}))
            st.markdown(f'<span class="chip">📑 Pages: {pages_txt}</span>', unsafe_allow_html=True)
            with st.expander("View source text"):
                for s in m["sources"]:
                    st.markdown(f"**Page {s['page']}**")
                    st.caption(s["text"])

if not st.session_state.chat:
    st.markdown("#### 💡 Try these")
    ex = [
        "What is the main contribution of this paper?",
        "Which dataset and method were used?",
        "Summarize the results and limitations.",
    ]
    cols = st.columns(len(ex))
    for col, e in zip(cols, ex):
        col.button(e, on_click=set_pending, args=(e,), use_container_width=True)

q = st.chat_input("Ask something about the paper...")
if not q and st.session_state.get("pending"):
    q = st.session_state.pending
    st.session_state.pending = None

if q:
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(q)
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Thinking..."):
            hits = retrieve(st.session_state.col, q, k)
            ans = answer(q, hits, st.session_state.history)
        st.markdown(ans)

    sources = [{"page": m["page"], "text": d[:400]} for d, m in hits]
    st.session_state.history += [
        {"role": "user", "content": q},
        {"role": "assistant", "content": ans},
    ]
    st.session_state.chat += [
        {"role": "user", "text": q},
        {"role": "assistant", "text": ans, "sources": sources},
    ]
    st.rerun()