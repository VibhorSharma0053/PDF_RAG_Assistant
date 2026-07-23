import streamlit as st
import requests
if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = None

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="PDF RAG Assistant", layout="wide")

st.title("📄 PDF RAG Assistant")
st.write("Upload a PDF and ask questions about it.")

# ----------- Upload Section -----------

st.header("1️⃣ Upload PDF")

uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])

if uploaded_file is not None:

    if st.button("Upload and Process PDF"):

        files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}

        # Upload file
        upload_response = requests.post(
            f"{BACKEND_URL}/upload",
            files=files
        )

        if upload_response.status_code == 200:

            st.success("✅ PDF uploaded successfully!")
            

            # Store embeddings
            store_response = requests.post(
                f"{BACKEND_URL}/store-embeddings",
                params={"filename": uploaded_file.name}
            )

            if store_response.status_code == 200:
                st.success("✅ Embeddings stored successfully!")
                st.session_state.uploaded_filename = uploaded_file.name
            else:
                st.error("❌ Error storing embeddings.")
                st.json(store_response.json())

        else:
            st.error("❌ Error uploading file.")
            st.json(upload_response.json())

# ----------- Ask Question Section -----------

st.header("2️⃣ Ask a Question")

question = st.text_input("Enter your question about the uploaded PDF")
if st.button("Ask Question"):

    if not question.strip():
        st.warning("Please enter a question.")
    elif not st.session_state.uploaded_filename:
        st.warning("Please upload and process a PDF first.")
    else:
        with st.spinner("Thinking... 🤔 Generating answer from your PDF..."):

            try:
                response = requests.post(
                    f"{BACKEND_URL}/ask",
                    params={"question": question},
                    timeout=300
                )

                if response.status_code == 200:

                    data = response.json()

                    if "error" in data:
                        st.error(data["error"])
                        if "details" in data:
                            st.write(data["details"])
                    else:
                        st.subheader("📌 Answer")
                        st.write(data.get("answer", "No answer returned."))

                        st.subheader("📚 Sources")

                        sources = data.get("sources", [])

                        if sources:
                            for i, source in enumerate(sources):
                                with st.expander(
                                    f"Source {i+1} — {source.get('source')} (Chunk {source.get('chunk_index')})"
                                ):
                                    st.write(source.get("text"))
                        else:
                            st.write("No sources found.")

                else:
                    st.error("❌ Error getting answer.")
                    st.json(response.json())

            except Exception as e:
                st.error("❌ Backend connection error.")
                st.write(str(e))