import hashlib
import streamlit as st
from openai import OpenAI
from gtts import gTTS
from io import BytesIO

from agent import run_mindmate_agent


st.set_page_config(
    page_title="MindMate AI",
    page_icon="🧠",
    layout="centered"
)


st.title("🧠 MindMate AI")
st.caption("Your AI companion for general mental wellness support.")

st.warning(
    "MindMate AI is an educational wellness tool, not a doctor, "
    "therapist, diagnostic system, or emergency service. "
    "Please avoid sharing identifying or highly sensitive information."
)


if "messages" not in st.session_state:
    st.session_state.messages = []

if "processed_inputs" not in st.session_state:
    st.session_state.processed_inputs = set()


def transcribe_audio(audio_file):
    client = OpenAI(
        api_key=st.secrets["OPENAI_API_KEY"]
    )

    audio_file.seek(0)

    result = client.audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=(
            audio_file.name or "recording.wav",
            audio_file.getvalue(),
            audio_file.type or "audio/wav"
        )
    )

    return result.text


def speak_text(text, language):
    audio_buffer = BytesIO()

    tts = gTTS(
        text=text,
        lang=language
    )

    tts.write_to_fp(audio_buffer)
    audio_buffer.seek(0)

    return audio_buffer


def process_message(user_message):
    if not user_message.strip():
        return

    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.spinner("MindMate is thinking..."):
        result = run_mindmate_agent(
            user_message,
            st.session_state.messages[:-1]
        )

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"]
    })

    st.session_state.last_sources = result["sources"]


# Display conversation history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Text chat
user_text = st.chat_input("How are you feeling today?")

if user_text:
    process_message(user_text)
    st.rerun()


st.divider()

# Voice input
st.subheader("🎙️ Talk to MindMate")

audio_file = st.audio_input("Record your message")

if audio_file is not None:
    audio_hash = hashlib.sha256(
        audio_file.getvalue()
    ).hexdigest()

    if audio_hash not in st.session_state.processed_inputs:
        try:
            with st.spinner("Transcribing your voice..."):
                transcribed_text = transcribe_audio(audio_file)

            st.write("**You said:**", transcribed_text)

            st.session_state.processed_inputs.add(audio_hash)

            process_message(transcribed_text)
            st.rerun()

        except Exception as error:
            st.error(
                "Voice processing failed. Please try again "
                "or use the text chat."
            )
            st.caption(str(error))


# Display sources
if st.session_state.get("last_sources"):
    with st.expander("Knowledge-base sources"):
        for source in st.session_state.last_sources:
            st.write("•", source)


# Voice response
if st.session_state.messages:
    latest_message = st.session_state.messages[-1]

    if latest_message["role"] == "assistant":
        st.subheader("🔊 Listen to the response")

        language_choice = st.selectbox(
            "Audio language",
            ["English", "Urdu"]
        )

        language_code = (
            "en" if language_choice == "English" else "ur"
        )

        if st.button("Play response"):
            try:
                audio = speak_text(
                    latest_message["content"],
                    language_code
                )

                st.audio(
                    audio,
                    format="audio/mp3"
                )

            except Exception:
                st.error(
                    "Audio generation failed. You can still read "
                    "the response above."
                )


if st.button("Clear conversation"):
    st.session_state.messages = []
    st.session_state.processed_inputs = set()
    st.session_state.last_sources = []
    st.rerun()
