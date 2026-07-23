from fastapi import FastAPI, UploadFile, File
import os
import shutil
from app.pdf_utils import extract_text_from_pdf
from app.chunking import chunk_text
from app.embeddings import get_embeddings
from app.vector_store import add_chunks_to_db
from app.vector_store import query_vector_db
from app.llm import generate_answer

# Create FastAPI app
app = FastAPI()

# Define upload folder path
UPLOAD_FOLDER = "data/uploads"

# Make sure upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.get("/")
def read_root():
    return {"message": "PDF RAG Assistant Backend is running ✅"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file and save it to the uploads folder
    """

    # Check file type
    if not file.filename.endswith(".pdf"):
        return {"error": "Only PDF files are allowed."}

    # Create full file path
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save file to disk
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": f"File '{file.filename}' uploaded successfully ✅",
        "file_path": file_path
    }


@app.get("/extract-text")
def extract_text(filename: str):
    """
    Extract text from an uploaded PDF
    """

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    # Check if file exists
    if not os.path.exists(file_path):
        return {"error": "File not found."}

    text = extract_text_from_pdf(file_path)

    return {
        "filename": filename,
        "text_preview": text[:1000]  # Return first 1000 characters only
    }

@app.get("/chunk-text")
def chunk_pdf_text(filename: str):
    """
    Extract text and split into chunks
    """

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(file_path):
        return {"error": "File not found."}

    # Extract full text
    full_text = extract_text_from_pdf(file_path)

    # Create chunks
    chunks = chunk_text(full_text)

    return {
        "filename": filename,
        "total_chunks": len(chunks),
        "first_chunk_preview": chunks[0] if chunks else "No text found"
    }

@app.get("/test-embedding")
def test_embedding(filename: str):
    """
    Extract, chunk, and generate embeddings for first 3 chunks
    """

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(file_path):
        return {"error": "File not found."}

    # Extract text
    full_text = extract_text_from_pdf(file_path)

    # Chunk text
    chunks = chunk_text(full_text)

    if not chunks:
        return {"error": "No text found in PDF."}

    # Take first 3 chunks for testing
    sample_chunks = chunks[:3]

    # Generate embeddings
    embeddings = get_embeddings(sample_chunks)

    return {
        "total_chunks": len(chunks),
        "embedding_vector_length": len(embeddings[0]),
        "sample_embedding_preview": embeddings[0][:10].tolist()
    }

@app.post("/store-embeddings")
def store_embeddings(filename: str):
    """
    Extract, chunk, embed, and store PDF in vector database
    """

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(file_path):
        return {"error": "File not found."}

    # 1. Extract text
    full_text = extract_text_from_pdf(file_path)

    # 2. Chunk text
    chunks = chunk_text(full_text)

    if not chunks:
        return {"error": "No text found in PDF."}

    # 3. Generate embeddings
    embeddings = get_embeddings(chunks)

    # 4. Store in ChromaDB
    count = add_chunks_to_db(chunks, embeddings, filename)

    return {
        "message": f"Successfully stored {count} chunks in vector DB ✅",
        "filename": filename
    }

@app.post("/ask-retrieve")
def ask_retrieve(question: str):
    """
    Convert question to embedding and retrieve similar chunks
    """

    # 1. Convert question to embedding
    question_embedding = get_embeddings([question])[0]

    # 2. Query vector database
    results = query_vector_db(question_embedding)

    # Extract retrieved chunks
    retrieved_chunks = results.get("documents", [[]])[0]

    return {
        "question": question,
        "retrieved_chunks": retrieved_chunks
    }

@app.post("/ask")
def ask_question(question: str):
    """
    Retrieve relevant PDF chunks and generate an answer using Ollama.
    """

    # Check that the user entered a question
    if not question.strip():
        return {
            "error": "Question cannot be empty."
        }

    # Convert the question into an embedding
    question_embedding = get_embeddings([question])[0]

    # Retrieve relevant chunks from ChromaDB
    results = query_vector_db(
        query_embedding=question_embedding,
        top_k=3
    )

    retrieved_documents = results.get("documents", [[]])[0]
    retrieved_metadatas = results.get("metadatas", [[]])[0]
    retrieved_distances = results.get("distances", [[]])[0]

    # Check whether anything was retrieved
    if not retrieved_documents:
        return {
            "question": question,
            "answer": "No PDF content has been stored yet.",
            "sources": []
        }

    # Add labels to each context chunk
    context_parts = []

    for index, document in enumerate(retrieved_documents):
        context_parts.append(
            f"[Context Chunk {index + 1}]\n{document}"
        )

    context = "\n\n".join(context_parts)

    # Send the question and context to Ollama
    try:
        answer = generate_answer(
            question=question,
            context=context
        )
    except Exception as e:
        return {
            "error": "Error communicating with Ollama.",
            "details": str(e)
        }

    # Prepare source information for the response
    sources = []

    for index, document in enumerate(retrieved_documents):
        metadata = {}

        if index < len(retrieved_metadatas):
            metadata = retrieved_metadatas[index] or {}

        source_item = {
            "text": document,
            "source": metadata.get("source", "Unknown file"),
            "chunk_index": metadata.get("chunk_index", index)
        }

        if index < len(retrieved_distances):
            source_item["distance"] = float(retrieved_distances[index])

        sources.append(source_item)

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }