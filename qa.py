import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM = (
    "You answer questions about a research paper. Use ONLY the given context. "
    "If the answer is not in the context, say 'Not found in the paper.' "
    "Mention page numbers like (p. 3) in your answer. Keep answers clear and simple."
)

def answer(question, hits, history):
    context = "\n\n".join(f"[Page {m['page']}] {d}" for d, m in hits)

    contents = []
    for h in history[-6:]:
        role = "model" if h["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part(text=h["content"])]))
    contents.append(types.Content(
        role="user",
        parts=[types.Part(text=f"Context:\n{context}\n\nQuestion: {question}")],
    ))

    r = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            max_output_tokens=2000,
        ),
    )
    return r.text