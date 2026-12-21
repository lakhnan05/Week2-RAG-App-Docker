import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langsmith.wrappers import wrap_openai
from openai import OpenAI
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "documents"
STORE_PATH = ROOT_DIR / "my_store"

load_dotenv(ROOT_DIR / ".env")
app = FastAPI(title="RAG Server")


class AskRequest(BaseModel):
    question: str
    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    top_k: int = 5


def get_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("OPENAI_API_KEY is missing in .env")
    return key


def get_embeddings() -> OpenAIEmbeddings:
    return OpenAIEmbeddings(model="text-embedding-3-small", api_key=get_api_key())


@app.get("/health")
def health():
    return {"store_ready": STORE_PATH.is_file()}


@app.post("/index")
def index_pdfs():
    pdfs = sorted(DOCS_DIR.glob("*.pdf"))
    if not pdfs:
        raise HTTPException(status_code=400, detail="No PDFs found in documents/")

    docs = []
    for pdf in pdfs:
        pages = PyPDFLoader(str(pdf)).load()
        docs.extend(p for p in pages if p.page_content.strip())

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=800, chunk_overlap=100
    ).split_documents(docs)

    store = InMemoryVectorStore.from_texts(
        texts=[c.page_content for c in chunks],
        embedding=get_embeddings(),
        metadatas=[c.metadata for c in chunks],
    )
    store.dump(str(STORE_PATH))
    return {"pdfs": len(pdfs), "chunks": len(chunks)}


@app.post("/ask")
def ask(req: AskRequest):
    if not STORE_PATH.is_file():
        raise HTTPException(status_code=404, detail="Run /index first")

    store = InMemoryVectorStore.load(str(STORE_PATH), embedding=get_embeddings())
    results = store.as_retriever(search_kwargs={"k": req.top_k}).invoke(req.question)

    context_parts = []
    citations = []
    sources = []

    for i, doc in enumerate(results, start=1):
        name = Path(doc.metadata.get("source", "Unknown")).name
        page = doc.metadata.get("page")
        page_label = f"Page {int(page) + 1}" if page is not None else "Page unknown"
        context_parts.append(f"[{name} - {page_label}]\n{doc.page_content}")
        citations.append({"rank": i, "source": name, "page": page_label, "snippet": doc.page_content.strip()})
        sources.append(f"{name} - {page_label}")

    client = wrap_openai(OpenAI(api_key=get_api_key()))
    resp = client.chat.completions.create(
        model=req.model,
        temperature=req.temperature,
        messages=[
            {"role": "system", "content": "Answer only from the provided context."},
            {"role": "user", "content": f"Context:\n{'\n\n'.join(context_parts)}\n\nQuestion:\n{req.question}"},
        ],
    )

    return {
        "question": req.question,
        "answer": resp.choices[0].message.content or "",
        "sources": " | ".join(dict.fromkeys(sources)),
        "citations": citations,
    }