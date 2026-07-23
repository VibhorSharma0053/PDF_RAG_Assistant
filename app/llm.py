import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "mistral"


def generate_answer(question: str, context: str) -> str:
    """
    Generate an answer using Ollama and the retrieved PDF context.
    """

    prompt = f"""
You are an AI assistant that answers questions strictly using the provided PDF context.

Your task:
- Answer ONLY using the information in the context below.
- Do NOT use outside knowledge.
- If the answer is not clearly found in the context, say:
  "I could not find the answer in the uploaded PDFs."
- Be clear and concise.
- If possible, reference which context chunk your answer came from (e.g., Context Chunk 1).

---------------------
Context:
{context}
---------------------

Question:
{question}

Answer:
"""

    request_data = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=request_data,
        timeout=300
    )

    response.raise_for_status()

    response_data = response.json()

    answer = response_data.get("response", "").strip()

    return answer