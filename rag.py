import os
import re

KNOWLEDGE_FOLDER = "knowledge_base"


def load_documents():
    documents = []

    if not os.path.isdir(KNOWLEDGE_FOLDER):
        return documents

    for filename in os.listdir(KNOWLEDGE_FOLDER):
        if filename.endswith(".txt"):
            path = os.path.join(KNOWLEDGE_FOLDER, filename)

            with open(path, "r", encoding="utf-8") as file:
                documents.append({
                    "source": filename,
                    "content": file.read()
                })

    return documents


def retrieve_context(question, top_k=2):
    documents = load_documents()

    if not documents:
        return []

    words = set(re.findall(r"\w+", question.lower()))

    scored_documents = []

    for document in documents:
        content_words = set(
            re.findall(r"\w+", document["content"].lower())
        )

        score = len(words.intersection(content_words))

        if score > 0:
            scored_documents.append({
                "source": document["source"],
                "content": document["content"],
                "score": score
            })

    scored_documents.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return scored_documents[:top_k]
