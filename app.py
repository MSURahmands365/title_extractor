import streamlit as st
import requests

st.set_page_config(
    page_title="AI Title Generator",
    page_icon="🧠",
    layout="centered"
)

st.markdown("## 🧠 AI Title Generator")
st.caption("Generate concise 5-word titles using extractive + abstractive NLP")

st.divider()

user_input = st.text_area(
    "Input Text",
    placeholder="Paste your article, paragraph, or document here...",
    height=180
)

# --- NEW CACHE OPTION ---
# Added a toggle to allow users to choose whether to use cached results
use_cache = st.toggle("Use cached results", value=True, help="When enabled, the AI will try to retrieve previously generated titles for similar text to save time.")

with st.sidebar:
    st.header("Connection Settings")
    api_base = st.text_input("Backend API URL", value="http://127.0.0.1:8000")

# Then update your API_URL variable
API_URL = f"{api_base}/generate-title"

if st.button("Generate Title", use_container_width=True):
    if not user_input.strip():
        st.warning("Please enter some text.")
    else:
        with st.spinner("Running NLP pipeline..."):
            try:
                # Updated the request payload to include use_cache
                response = requests.post(
                    API_URL,
                    json={
                        "text": user_input,
                        "use_cache": use_cache  # Passing the UI value here
                    },
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()

                    extractive = data.get("extractive_title")
                    final = data.get("final_title")
                    p_time = data.get("processing_time") # Optional: show the speed

                    st.divider()

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Extractive Candidate")
                        st.info(extractive)
                        st.caption("Rule-based · POS + keyword anchors")

                    with col2:
                        st.subheader("Final AI Title")
                        st.success(f"**{final}**")
                        st.caption(f"LLM-refined · Processed in {p_time}s")

                    st.divider()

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