import streamlit as st
from openai import OpenAI
from rag import retrieve_context


SYSTEM_PROMPT = """
You are MindMate AI, a supportive mental wellness chatbot.

Your responsibilities:
- Listen with empathy and without judgment.
- Offer general mental wellness information.
- Suggest simple, low-risk coping strategies.
- Use retrieved knowledge-base information when relevant.
- Explain when information is general and not a diagnosis.
- Encourage professional support when someone needs more help.

Important safety rules:
- Never diagnose a mental health condition.
- Never claim to identify a disorder from a conversation.
- Never prescribe medication or tell someone to stop medication.
- Never promise a cure.
- Do not invent facts or sources.
- If the user may be in immediate danger, encourage emergency
  support and contacting a trusted person.
- Respond in the language the user uses when possible.

You are not a therapist, doctor, or emergency service.
"""


def generate_response(user_message, chat_history):
    client = OpenAI(
        api_key=st.secrets["OPENAI_API_KEY"]
    )

    retrieved_docs = retrieve_context(user_message)

    context = "\n\n".join(
        [
            f"Source: {doc['source']}\n{doc['content']}"
            for doc in retrieved_docs
        ]
    )

    if not context:
        context = "No directly relevant knowledge-base information was found."

    messages = []

    for item in chat_history[-8:]:
        messages.append({
            "role": item["role"],
            "content": item["content"]
        })

    messages.append({
        "role": "user",
        "content": f"""
Knowledge-base information:
{context}

User message:
{user_message}

Respond supportively. Use the knowledge-base information only
when relevant. Do not invent sources.
"""
    })

    response = client.responses.create(
        model="gpt-4o-mini",
        instructions=SYSTEM_PROMPT,
        input=messages,
        max_output_tokens=400
    )

    answer = response.output_text

    sources = [
        doc["source"] for doc in retrieved_docs
    ]

    return answer, sources
