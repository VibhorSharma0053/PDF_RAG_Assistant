import chromadb
import uuid

# Initialize local persistent ChromaDB client
client = chromadb.PersistentClient(path="./chroma_db")

# Create or get a collection
collection = client.get_or_create_collection(name="pdf_rag_collection")


def add_chunks_to_db(chunks: list, embeddings, filename: str):
    """
    Store chunks, embeddings, and metadata in ChromaDB
    """

    # Generate unique IDs for each chunk
    ids = [str(uuid.uuid4()) for _ in chunks]

    # Create metadata for each chunk
    metadatas = [{"source": filename, "chunk_index": i} for i in range(len(chunks))]

    # Add to ChromaDB
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )

    return len(ids)

def query_vector_db(query_embedding, top_k: int = 3):
    """
    Retrieve the most similar chunks from ChromaDB.
    """

    total_items = collection.count()

    if total_items == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    # Make sure top_k is not larger than the number of stored chunks
    top_k = min(top_k, total_items)

    # Convert NumPy array to a normal Python list if necessary
    if hasattr(query_embedding, "tolist"):
        query_embedding = query_embedding.tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    return results