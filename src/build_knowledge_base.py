
from pathlib import Path

# Knowledge base folder
KNOWLEDGE_BASE_DIR = Path("data/knowledge_base")


def load_documents():

    documents = []

    # Read every text file
    for file_path in KNOWLEDGE_BASE_DIR.glob("*.txt"):

        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

        documents.append({
            "source": file_path.name,
            "content": content
        })

    return documents


def split_into_chunks(text, chunk_size=500, overlap=50):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def build_knowledge_base():

    documents = load_documents()

    all_chunks = []

    for document in documents:

        chunks = split_into_chunks(document["content"])

        for chunk in chunks:

            all_chunks.append({
                "source": document["source"],
                "text": chunk
            })

    print("Documents loaded:", len(documents))
    print("Total chunks created:", len(all_chunks))

    for i, chunk in enumerate(all_chunks):
        print(f"\nChunk {i + 1}")
        print("Source:", chunk["source"])
        print("Text:", chunk["text"])

    return all_chunks


if __name__ == "__main__":
    build_knowledge_base()
