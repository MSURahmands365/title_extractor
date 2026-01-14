import streamlit as st
import requests

# -------------------------------
# Page Configuration
# -------------------------------
st.set_page_config(
    page_title="AI Title Generator",
    page_icon="🧠",
    layout="centered"
)

# -------------------------------
# Header
# -------------------------------
st.markdown("## 🧠 AI Title Generator")
st.caption("Generate concise 5-word titles using extractive + abstractive NLP")

st.divider()

# -------------------------------
# User Input
# -------------------------------
user_input = st.text_area(
    "Input Text",
    placeholder="Paste your article, paragraph, or document here...",
    height=180
)

API_URL = "http://localhost:8000/generate-title"

# -------------------------------
# Generate Button
# -------------------------------
if st.button("Generate Title", use_container_width=True):
    if not user_input.strip():
        st.warning("Please enter some text.")
    else:
        with st.spinner("Running NLP pipeline..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"text": user_input},
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()

                    extractive = data.get("extractive_title")
                    final = data.get("final_title")

                    st.divider()

                    # -------------------------------
                    # Results
                    # -------------------------------
                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Extractive Candidate")
                        st.info(extractive)
                        st.caption("Rule-based · POS + keyword anchors")

                    with col2:
                        st.subheader("Final AI Title")
                        st.success(f"**{final}**")
                        st.caption("LLM-refined · 5-word abstractive summary")

                    st.divider()

                    # -------------------------------
                    # Copy Area
                    # -------------------------------
                    st.text_input(
                        "Copy final title",
                        value=final,
                        label_visibility="visible"
                    )

                else:
                    st.error(f"API Error {response.status_code}")
                    st.code(response.text)

            except Exception as e:
                st.error("Failed to connect to backend")
                st.exception(e)
