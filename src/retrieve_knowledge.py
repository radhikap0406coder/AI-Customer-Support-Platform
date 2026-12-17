
from pathlib import Path
import json
import faiss
from sentence_transformers import SentenceTransformer

INDEX_PATH = Path("models/knowledge_base.index")
METADATA_PATH = Path("models/knowledge_base_metadata.json")

print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

index = faiss.read_index(str(INDEX_PATH))

with open(METADATA_PATH, "r", encoding="utf-8") as file:
    metadata = json.load(file)


def retrieve_documents(question, top_k=2):
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    scores, indices = index.search(question_embedding, top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        results.append({
            "source": metadata[idx]["source"],
            "text": metadata[idx]["text"],
            "similarity_score": float(score)
        })

    return results


if __name__ == "__main__":
    question = input("\nEnter customer question: ")

    results = retrieve_documents(question)

    print("\nRelevant policy information:")

    for result in results:
        print("\nSource:", result["source"])
        print("Similarity:", round(result["similarity_score"], 4))
        print("Content:", result["text"])
