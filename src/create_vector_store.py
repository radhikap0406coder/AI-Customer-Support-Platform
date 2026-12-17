
from pathlib import Path
import json
import faiss
from sentence_transformers import SentenceTransformer

from build_knowledge_base import build_knowledge_base


# Paths to save our vector database
MODEL_DIR = Path("models")
INDEX_PATH = MODEL_DIR / "knowledge_base.index"
METADATA_PATH = MODEL_DIR / "knowledge_base_metadata.json"

MODEL_DIR.mkdir(exist_ok=True)


# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


def create_vector_store():

    # Get document chunks
    chunks = build_knowledge_base()

    if not chunks:
        raise ValueError("No document chunks found!")

    # Extract text
    texts = [chunk["text"] for chunk in chunks]

    print("\nGenerating embeddings...")

    # Convert text into vectors
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    print("Embedding shape:", embeddings.shape)

    # Create FAISS index
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    # Store embeddings in FAISS
    index.add(embeddings)

    # Save FAISS index
    faiss.write_index(index, str(INDEX_PATH))

    # Save corresponding document information
    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4)

    print("\nVector database created successfully!")
    print("Total vectors:", index.ntotal)
    print("Index saved at:", INDEX_PATH)
    print("Metadata saved at:", METADATA_PATH)


if __name__ == "__main__":
    create_vector_store()
