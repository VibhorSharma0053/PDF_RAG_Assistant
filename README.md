<div align="center">

# 📄 PDF RAG Assistant

### End-to-End Local Retrieval-Augmented Generation (RAG) System

A fully local PDF Question-Answering system built with **FastAPI**, **ChromaDB**, **SentenceTransformers**, **Ollama (Mistral)**, and **Streamlit**.

Upload PDF documents, ask natural language questions, and get grounded, source-cited answers — all running entirely on your machine, with no paid APIs required.

[Features](#-features) • [Architecture](#-architecture) • [Tech Stack](#-tech-stack) • [Installation](#️-installation--setup) • [Usage](#-usage) • [Roadmap](#-roadmap)

</div>

---

## 🚀 Features

- ✅ Upload one or more PDF files
- ✅ Automatic text extraction and processing
- ✅ Intelligent text chunking with overlap for better context retention
- ✅ Embedding generation using SentenceTransformers
- ✅ Persistent vector storage using ChromaDB
- ✅ Semantic similarity search (Top-K retrieval)
- ✅ Grounded answer generation using a local LLM (Ollama / Mistral)
- ✅ Source citation display for transparency
- ✅ 100% local execution — no paid APIs required

---

## 🧠 Architecture

How a question travels through the system, from upload to answer:

```
User (Streamlit UI)
        │
        ▼
FastAPI Backend
        │
        ▼
PDF Upload → Text Extraction (PyMuPDF)
        │
        ▼
Chunking (Custom Overlapping Strategy)
        │
        ▼
Embeddings (SentenceTransformers)
        │
        ▼
ChromaDB (Vector Store)
        │
        ▼
Semantic Retrieval (Top-K Similar Chunks)
        │
        ▼
Context + Question → Ollama (Mistral LLM)
        │
        ▼
Grounded Answer + Source Citations
```

### Indexing vs. Retrieval

| Phase | Steps |
|---|---|
| 🔹 **Indexing** | Extract PDF text → Split into chunks → Generate embeddings → Store in vector database |
| 🔹 **Retrieval** | Convert question to embedding → Retrieve top-k similar chunks → Inject context into LLM prompt → Generate grounded answer |

---

## 🛠 Tech Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend API | FastAPI |
| Frontend UI | Streamlit |
| PDF Text Extraction | PyMuPDF |
| Embeddings | SentenceTransformers |
| Vector Database | ChromaDB |
| LLM | Ollama (Mistral) |
| Backend Communication | Requests |

---

## 📂 Project Structure

```
pdf_rag_assistant/
│
├── app/
│   ├── main.py            # FastAPI entry point
│   ├── pdf_utils.py       # PDF text extraction
│   ├── chunking.py        # Text chunking logic
│   ├── embeddings.py      # Embedding generation
│   ├── vector_store.py    # ChromaDB integration
│   └── llm.py             # Ollama LLM integration
│
├── frontend/
│   └── streamlit_app.py   # Streamlit UI
│
├── data/uploads/          # Uploaded PDFs (ignored in Git)
├── chroma_db/              # Vector database storage (ignored in Git)
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/pdf-rag-assistant.git
cd pdf-rag-assistant
```

### 2️⃣ Create a Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # macOS/Linux
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Install & Start Ollama

Download Ollama from [ollama.com](https://ollama.com), then pull the Mistral model:

```bash
ollama pull mistral
```

Make sure the Ollama service is running before starting the app.

---

## ▶️ Running the Application

**Start the Backend (FastAPI):**

```bash
uvicorn app.main:app --reload
```

The backend will be available at:
```
http://127.0.0.1:8000
```

**Start the Frontend (Streamlit)** — in a separate terminal:

```bash
streamlit run frontend/streamlit_app.py
```

The frontend will be available at:
```
http://localhost:8501
```

---

## 📌 Usage

1. Upload a PDF document
2. Wait for embeddings to be generated
3. Ask questions about the document's content
4. View the generated, grounded answer
5. Expand the sources panel to inspect the retrieved chunks

---

## ⚠️ Limitations (Version 1)

- No hybrid search (keyword + vector)
- No reranking model
- No page-number citations
- No conversation memory
- Retrieval quality is sensitive to chunk size

---

## 🔮 Roadmap

- [ ] Hybrid search (BM25 + Vector Search)
- [ ] Cross-encoder reranking
- [ ] Token-based chunking
- [ ] Page-level citation support
- [ ] Streaming responses
- [ ] Docker deployment
- [ ] Cloud deployment

---

## 🎓 Learning Outcomes

This project demonstrates practical, hands-on understanding of:

- Retrieval-Augmented Generation (RAG)
- Embeddings & semantic search
- Vector databases
- Prompt engineering
- Local LLM integration
- Backend–frontend communication
- Modular AI system design

---

## 📜 License

This project is intended for educational and portfolio purposes.
