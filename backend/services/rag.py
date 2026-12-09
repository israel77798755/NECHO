
from pathlib import Path

from sentence_transformers import SentenceTransformer
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS

from backend.services.rag_loader import (
    load_roadmap_documents,
    split_roadmap_documents,
)


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]
INDEX_DIR = PROJECT_ROOT / "storage" / "faiss_index"

# Local embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


class LocalEmbeddings(Embeddings):
    """Generate embeddings using a local Sentence Transformers model."""

    def __init__(self):
        self.model = SentenceTransformer(
            EMBEDDING_MODEL,
            device="cpu"
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        return vectors.tolist()

    def embed_query(self, text: str) -> list[float]:
        vector = self.model.encode(
            text,
            normalize_embeddings=True
        )

        return vector.tolist()


# Reuse loaded models and vector databases.
_embeddings = None
_vector_store = None


def get_embeddings() -> LocalEmbeddings:
    """Load the embedding model once and reuse it."""

    global _embeddings

    if _embeddings is None:
        _embeddings = LocalEmbeddings()

    return _embeddings


def build_vector_store() -> dict:
    """Load, split, embed and save roadmap documents in FAISS."""

    global _vector_store

    documents = load_roadmap_documents()
    chunks = split_roadmap_documents(documents)

    if not chunks:
        raise ValueError("No roadmap chunks are available.")

    embeddings = get_embeddings()

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    INDEX_DIR.mkdir(parents=True, exist_ok=True)

    vector_store.save_local(str(INDEX_DIR))

    _vector_store = vector_store

    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "index_location": str(INDEX_DIR),
    }


def load_vector_store() -> FAISS:
    """Load an existing FAISS index from local storage."""

    global _vector_store

    index_file = INDEX_DIR / "index.faiss"
    metadata_file = INDEX_DIR / "index.pkl"

    if not index_file.exists() or not metadata_file.exists():
        raise FileNotFoundError(
            "FAISS index not found. Build the vector store first."
        )

    _vector_store = FAISS.load_local(
        folder_path=str(INDEX_DIR),
        embeddings=get_embeddings(),
        allow_dangerous_deserialization=True
    )

    return _vector_store


def get_vector_store() -> FAISS:
    """Return the existing vector store or load it."""

    global _vector_store

    if _vector_store is None:
        _vector_store = load_vector_store()

    return _vector_store


def retrieve_relevant_documents(
    query: str,
    k: int = 4
) -> list:
    """Retrieve the most relevant roadmap chunks for a question."""

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if k < 1:
        raise ValueError("k must be at least 1.")

    vector_store = get_vector_store()

    return vector_store.similarity_search(
        query=query,
        k=k
    )


def get_relevant_context(
    query: str,
    k: int = 4
) -> str:
    """Format retrieved roadmap chunks for the Gemini model."""

    documents = retrieve_relevant_documents(query, k)

    if not documents:
        return "No relevant roadmap information was found."

    context_parts = []

    for index, document in enumerate(documents, start=1):
        title = document.metadata.get("title", "Unknown roadmap")
        category = document.metadata.get("category", "Unknown category")

        context_parts.append(
            f"Source {index}: {title}\n"
            f"Category: {category}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n---\n\n".join(context_parts)
