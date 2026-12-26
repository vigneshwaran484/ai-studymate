"""Turn chunks into embeddings, store them in ChromaDB and search them."""

import hashlib
from functools import lru_cache
from pathlib import Path

import chromadb

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DATA_FOLDER = Path(__file__).parent / "data" / "chroma"
COLLECTION_NAME = "study_chunks"
BATCH_SIZE = 1000  # ChromaDB limits how many chunks can be added in one call


@lru_cache(maxsize=1)
def load_model():
    """Load the embedding model once. The first run downloads it (about 90 MB)."""
    # Imported here because it is slow, and only needed when embedding.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME, device="cpu")


def embed_texts(texts):
    """Convert each text into a list of 384 numbers that represents its meaning."""
    return load_model().encode(texts, normalize_embeddings=True).tolist()


def open_collection():
    """Open the local database folder, creating it the first time."""
    client = chromadb.PersistentClient(
        path=str(DATA_FOLDER),
        settings=chromadb.Settings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        COLLECTION_NAME,
        embedding_function=None,  # we create the embeddings ourselves
        configuration={"hnsw": {"space": "cosine"}},
    )


def make_document_id(pdf_bytes):
    """The same file always gets the same ID, whatever it is called."""
    return hashlib.sha256(pdf_bytes).hexdigest()


def store_chunks(chunks, document_id):
    """Embed and save the chunks. Storing a document again replaces its old chunks."""
    # Embed first: if this fails, the chunks saved earlier are still there.
    embeddings = embed_texts([chunk["text"] for chunk in chunks]) if chunks else []

    collection = open_collection()
    collection.delete(where={"document_id": document_id})

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start : start + BATCH_SIZE]
        collection.add(
            ids=[f"{document_id}-{start + offset}" for offset in range(len(batch))],
            documents=[chunk["text"] for chunk in batch],
            embeddings=embeddings[start : start + BATCH_SIZE],
            metadatas=[
                {
                    "document_id": document_id,
                    "file_name": chunk["file_name"],
                    "page_number": chunk["page_number"],
                }
                for chunk in batch
            ],
        )


def search_chunks(question, document_id, limit=3):
    """Return the chunks of one document closest in meaning to the question.

    Distance is 0 for the same meaning and grows as the meanings differ.
    """
    found = open_collection().query(
        query_embeddings=embed_texts([question]),
        n_results=limit,
        where={"document_id": document_id},
    )
    return [
        {
            "text": text,
            "file_name": metadata["file_name"],
            "page_number": metadata["page_number"],
            "distance": distance,
        }
        for text, metadata, distance in zip(
            found["documents"][0],
            found["metadatas"][0],
            found["distances"][0],
            strict=True,
        )
    ]
