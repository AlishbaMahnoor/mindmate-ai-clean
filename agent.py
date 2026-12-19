from safety import detect_crisis, crisis_response
from ai_engine import generate_response


def run_mindmate_agent(user_message, chat_history):
    if detect_crisis(user_message):
        return {
            "answer": crisis_response(),
            "sources": [],
            "action": "safety_escalation"
        }

    answer, sources = generate_response(
        user_message,
        chat_history
    )

    return {
        "answer": answer,
        "sources": sources,
        "action": "knowledge_retrieval"
    }
