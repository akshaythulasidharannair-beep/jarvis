import streamlit as st
import pandas as pd
from google import genai

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.title("Stock Question Box")
st.write("Upload a stock or asset list (CSV), then ask a question in plain English.")
st.caption("Any columns work. Typical ones: item name, quantity, reorder level, location, purchase date.")

SAMPLE = "stock_data.csv"

with open(SAMPLE, "rb") as f:
    st.download_button("Download sample CSV", f, file_name=SAMPLE, mime="text/csv")

file = st.file_uploader("Choose a CSV file", type=["csv"])

if "use_sample" not in st.session_state:
    st.session_state.use_sample = False

if st.button("Use sample data"):
    st.session_state.use_sample = True

source = file if file else (SAMPLE if st.session_state.use_sample else None)

if source is not None:
    df = pd.read_csv(source, dtype={"barcode": str})
    st.dataframe(df)

    question = st.text_input("Ask about your data")

    if question:
        prompt = (
            "You are a stock and asset assistant. "
            "Answer only from this table. If the answer is not in it, say so.\n\n"
            f"{df.to_csv(index=False)}\n\nQuestion: {question}"
        )
        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )
        st.write(response.text)