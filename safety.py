def detect_crisis(text):
    crisis_words = [
        "suicide",
        "kill myself",
        "end my life",
        "want to die",
        "self harm",
        "hurt myself",
        "marna chahta",
        "khudkushi",
        "jaan dena"
    ]

    message = text.lower()
    return any(word in message for word in crisis_words)


def crisis_response():
    return """
I'm really sorry you're going through this. You deserve support,
and you don't have to handle this alone.

If you may act on thoughts of harming yourself, please contact
local emergency services or go to the nearest emergency department.
If possible, reach out to someone you trust and stay with them.

MindMate AI is not an emergency service or a substitute for
professional mental-health care.
"""
