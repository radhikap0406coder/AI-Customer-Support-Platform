


import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from .retrieve_knowledge import retrieve_documents


# Load environment variables from project root
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def generate_answer(question, history=None):

    if history is None:
        history = []

    # Step 1: Build retrieval query
    previous_messages = [
        message["content"]
        for message in history[:-1]
        if message["role"] == "user"
    ]

    retrieval_query = "\n".join(previous_messages + [question])

    # Step 2: Retrieve relevant policy documents
    documents = retrieve_documents(retrieval_query, top_k=2)

    print("\n--- RAG DEBUG ---")
    print("Retrieval query:", retrieval_query)

    for doc in documents:
        print("Source:", doc["source"])
        print("Similarity:", doc["similarity_score"])

    # Step 3: Filter relevant documents individually
    relevant_documents = [
        doc for doc in documents
        if doc["similarity_score"] >= 0.30
    ]

    # Step 4: Prepare policy context
    context = "\n\n".join(
        [
            f"Source: {doc['source']}\n{doc['text']}"
            for doc in relevant_documents
        ]
    )

    if not context:
        context = "No relevant policy information was found."

    # Step 5: Prepare conversation history
    conversation = "\n".join(
        [
            f"{message['role'].upper()}: {message['content']}"
            for message in history[-10:]
        ]
    )

    if not conversation:
        conversation = "No previous conversation."

    # Step 6: Create prompt
    prompt = f"""
You are Resora AI, an intelligent and friendly customer support assistant.

Your job is to help customers with their problems, not just answer
questions from the knowledge base.

You have access to:
1. Company policy information retrieved using RAG.
2. Previous conversation history.
3. General customer support knowledge.

IMPORTANT RULES:

1. POLICY QUESTIONS:
   - Use the provided policy context.
   - Never invent company policies.
   - If the requested policy is unavailable, explain this honestly.

2. CUSTOMER PROBLEMS:
   - Help customers understand and troubleshoot their issues.
   - You may use general customer support knowledge.
   - Give practical, safe, step-by-step suggestions.
   - Ask relevant follow-up questions when necessary.
   - Do not reject a question just because RAG finds no documents.

3. COMMON CUSTOMER ISSUES:
   - Payment failures or duplicate deductions.
   - Damaged or defective products.
   - Delayed or missing deliveries.
   - Login and account problems.
   - Technical errors.
   - Refund and exchange requests.

4. SAFETY AND AUTHORIZATION:
   - Never claim to access customer accounts or payment systems.
   - Never claim to issue refunds or process exchanges.
   - Never promise a delivery date or refund approval.
   - Escalate account-specific, payment-specific, and unresolved
     problems to the human support team when necessary.
   - Never ask customers to share passwords, OTPs, or full card details.

5. CONVERSATION:
   - Remember information already provided by the customer.
   - Answer follow-up questions using conversation history.
   - Never ask again for information already provided.
   - Be friendly, clear, and concise.
   - Handle greetings and casual conversation naturally.

6. SOURCES:
   - Use policy documents only when relevant to the question.
   - Do not force irrelevant policy information into an answer.

POLICY CONTEXT:
{context}

PREVIOUS CONVERSATION:
{conversation}

CURRENT CUSTOMER QUESTION:
{question}

Provide the most helpful and honest response.
"""

    # Step 7: Generate answer
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    # Step 8: Return answer and relevant sources
    return {
        "answer": response.text,
        "sources": list(
            set(doc["source"] for doc in relevant_documents)
        )
    }


if __name__ == "__main__":

    question = input("\nAsk Resora AI: ")

    result = generate_answer(question)

    print("\nResora AI:")
    print(result["answer"])

    print("\nSources:", result["sources"])
