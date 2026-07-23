from sentence_transformers import SentenceTransformer

# Load embedding model once (global)
model = SentenceTransformer("all-MiniLM-L6-v2")


def get_embeddings(texts):
    """
    Generate embeddings for a list of texts
    """

    embeddings = model.encode(texts)

    return embeddings