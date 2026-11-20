
import requests
import numpy as np
from pathlib import Path
from dataclasses import dataclass
import io

OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"

DOCS_DIR = Path("docs")
CHUNK_SIZE = 180
OVERLAP = 40


@dataclass
class Chunk:
    text: str
    source: str
    page: int


# 1. LOADING : charger les documents

def load_documents():
    from pypdf import PdfReader
    import docx

    passages = []

    for file in DOCS_DIR.iterdir():
        ext = file.suffix.lower()
        name = file.name

        try:
            if ext == ".pdf":
                pages = PdfReader(file).pages
                for i, page in enumerate(pages, 1):
                    text = (page.extract_text() or "").strip()
                    if text:
                        passages.append((text, name, i))

            elif ext == ".docx":
                document = docx.Document(file)
                text = "\n".join(p.text for p in document.paragraphs)
                if text.strip():
                    passages.append((text, name, 1))

            elif ext in {".txt", ".md"}:
                text = file.read_text(encoding="utf-8", errors="replace")
                if text.strip():
                    passages.append((text, name, 1))

        except Exception as e:
            print(f"Erreur {name}: {e}")

    return passages


# 2. CHUNKING : découper les textes

def chunk_text(passages):
    chunks = []

    for text, source, page in passages:
        words = text.split()
        step = CHUNK_SIZE - OVERLAP

        for start in range(0, len(words), step):
            piece = " ".join(words[start:start + CHUNK_SIZE])

            if piece.strip():
                chunks.append(Chunk(piece, source, page))

            if start + CHUNK_SIZE >= len(words):
                break

    return chunks


# 3. EMBEDDINGS : transformer les textes en vecteurs

def embed(texts):
    vectors = []

    for i in range(0, len(texts), 64):
        response = requests.post(
            f"{OLLAMA}/api/embed",
            json={
                "model": EMBED_MODEL,
                "input": texts[i:i + 64]
            },
            timeout=120
        )
        response.raise_for_status()
        vectors.extend(response.json()["embeddings"])

    return np.array(vectors)


# 4. RETRIEVAL : rechercher les chunks pertinents

def retrieve(question, chunks, vectors, k=3):
    q = embed([question])[0]

    q_norm = np.linalg.norm(q)
    if q_norm == 0:
        return []
    vectors_norm = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    scores = vectors_norm @ (q / q_norm)
    indices = np.argsort(scores)[::-1][:k]

    return [chunks[i] for i in indices]


# 5. GENERATION : interroger le modèle

def ask_llm(prompt):
    response = requests.post(
        f"{OLLAMA}/api/chat",
        json={
            "model": CHAT_MODEL,
            "stream": False,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["message"]["content"]


# 6. MAIN : exécution du RAG

def main():
    passages = load_documents()

    if not passages:
        print("Aucun document trouvé dans le dossier docs.")
        return

    chunks = chunk_text(passages)

    if not chunks:
        print("Aucun chunk exploitable.")
        return

    vectors = embed([c.text for c in chunks])

    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors = vectors / np.maximum(norms, 1e-12)

    print(f"Indexation terminée : {len(chunks)} chunks\n")

    while True:
        question = input("Ask: ").strip()

        if question.lower() in {"exit", "quit"}:
            break

        if not question:
            continue

        top = retrieve(question, chunks, vectors)

        context = "\n\n".join(c.text for c in top)

        prompt = f"""Answer using ONLY the context below.
        If the answer is not present, say "I don't know".

        Context:
        {context}

        Question: 
        {question}"""

        print("\n" + ask_llm(prompt))

        print("\nSources:")
        for c in top:
            print(f"- {c.source} (page {c.page})")


if __name__ == "__main__":
    main()
