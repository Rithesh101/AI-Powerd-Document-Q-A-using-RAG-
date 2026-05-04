import requests

from config import OLLAMA_MODEL, OLLAMA_URL


class OllamaError(RuntimeError):
    pass


def generate_answer(question, context_chunks):
    context = "\n\n".join(chunk["text"] for chunk in context_chunks)

    prompt = f"""You are an enterprise knowledge assistant.

Instructions:
- Answer using ONLY the provided context.
- Do NOT mention "context" in your answer.
- Do NOT copy large parts of the context verbatim.
- Write a natural, concise answer (2-4 sentences).
- If the answer is not in the context, say "I don't know".
- Optionally mention source filenames briefly if relevant.

Context:
{context}

Question:
{question}

Answer:"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            timeout=120,
        )
    except requests.RequestException as exc:
        raise OllamaError(
            "Could not reach Ollama. Start it with `ollama serve` and make sure it is listening on http://localhost:11434."
        ) from exc

    if response.status_code == 404:
        body = response.text.strip()
        detail = f" Ollama said: {body}" if body else ""
        raise OllamaError(
            f"Ollama returned 404 for model `{OLLAMA_MODEL}` at {OLLAMA_URL}.{detail} "
            f"Run `ollama pull {OLLAMA_MODEL}` and verify it appears in `ollama list`."
        )

    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        body = response.text.strip()
        detail = f" Ollama said: {body}" if body else ""
        raise OllamaError(f"Ollama request failed with HTTP {response.status_code}.{detail}") from exc

    return _clean_answer(response.json().get("response", ""))


def _clean_answer(answer):
    replacements = [
        "According to the provided context,",
        "According to the provided context",
        "According to the context,",
        "According to the context",
        "Based on the provided context,",
        "Based on the provided context",
        "Based on the context,",
        "Based on the context",
    ]

    cleaned = answer.strip()
    for phrase in replacements:
        if cleaned.lower().startswith(phrase.lower()):
            cleaned = cleaned[len(phrase) :].strip()

    return cleaned.lstrip(":-, ").strip()
