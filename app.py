import json

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

client = Groq(api_key=st.secrets["GROQ_API_KEY"])
MODEL = "openai/gpt-oss-120b"
STT_MODEL = "whisper-large-v3-turbo"

st.set_page_config(page_title="Jarvis", page_icon="🤖")
st.title("Jarvis")
st.caption("At your service, aks. Type or press the mic and speak.")

SYSTEM_PROMPT = (
    "You are Jarvis, a calm, witty personal assistant to aks, "
    "in the style of the assistant from Iron Man. "
    "Be polite, quick and a little dry. "
    "Keep answers short, in one to three sentences, because they are read aloud. "
    "Do not use lists, markdown or symbols. "
    "If you do not know something, say so plainly."
)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_audio" not in st.session_state:
    st.session_state.last_audio = None

with st.sidebar:
    speak = st.toggle("Speak answers", value=True)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.last_audio = None
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

audio = st.audio_input("Press the mic and talk to Jarvis")
typed = st.chat_input("Or type here")

question = None

if audio is not None:
    audio_bytes = audio.getvalue()
    audio_id = hash(audio_bytes)
    if audio_id != st.session_state.last_audio:
        st.session_state.last_audio = audio_id
        with st.spinner("Listening..."):
            result = client.audio.transcriptions.create(
                file=("speech.wav", audio_bytes),
                model=STT_MODEL,
                language="en",
            )
        question = result.text.strip() or None

if typed:
    question = typed

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "system", "content": SYSTEM_PROMPT}]
                + st.session_state.messages,
            )
            answer = response.choices[0].message.content
        st.write(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})

    if speak:
        components.html(
            "<button id='say' style='padding:8px 14px;font-size:15px;cursor:pointer'>"
            "🔊 Play Jarvis reply</button>"
            "<script>"
            "const text = " + json.dumps(answer) + ";"
            "function pickVoice() {"
            "  const voices = window.speechSynthesis.getVoices().filter(x => x.lang.startsWith('en'));"
            "  const wanted = ['Google UK English Male', 'Microsoft Ryan', 'Microsoft George',"
            "                  'Daniel', 'Arthur', 'Google UK English Female', 'Microsoft Sonia'];"
            "  for (const name of wanted) {"
            "    const hit = voices.find(x => x.name.includes(name));"
            "    if (hit) return hit;"
            "  }"
            "  return voices.find(x => x.lang === 'en-GB') || voices[0];"
            "}"
            "function say() {"
            "  const u = new SpeechSynthesisUtterance(text);"
            "  const v = pickVoice();"
            "  if (v) { u.voice = v; u.lang = v.lang; } else { u.lang = 'en-GB'; }"
            "  u.rate = 0.95;"
            "  u.pitch = 0.9;"
            "  window.speechSynthesis.cancel();"
            "  window.speechSynthesis.speak(u);"
            "}"
            "window.speechSynthesis.onvoiceschanged = () => {};"
            "document.getElementById('say').onclick = say;"
            "say();"
            "</script>",
            height=50,
        )