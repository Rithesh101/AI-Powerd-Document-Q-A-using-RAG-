# AI Enterprise Knowledge Assistant

A local full-stack Retrieval-Augmented Generation system for asking questions over uploaded enterprise documents.

## Project Structure

```text
.
+-- backend
|   +-- app.py
|   +-- config.py
|   +-- document_loader.py
|   +-- ollama_client.py
|   +-- rag_pipeline.py
|   +-- requirements.txt
|   +-- routes.py
|   +-- text_chunker.py
|   +-- vector_store.py
+-- frontend
    +-- index.html
    +-- package.json
    +-- src
        +-- main.jsx
        +-- styles.css
```

## Features

- Upload PDF, TXT, and DOCX documents.
- Extract text and chunk it into roughly 500-token passages.
- Embed chunks with `sentence-transformers/all-MiniLM-L6-v2`.
- Persist embeddings and source metadata in ChromaDB.
- Retrieve the top-k relevant chunks for each question.
- Send retrieved context to a local Ollama `llama3:8b` model.
- Return the answer with source text snippets.

## Prerequisites

- 64-bit Python 3.11 or 3.12
- Node.js 18 or newer
- Ollama installed and running locally

Install and start the Ollama model:

```bash
ollama pull llama3
ollama serve
```

If Ollama is already running as a service, you only need `ollama pull llama3`.

Verify Ollama before asking questions:

```bash
ollama list
curl http://localhost:11434/api/tags
```

The model name in `backend/config.py` must match the name shown by `ollama list`. For example, if `ollama list` shows `llama3:8b`, use that exact value. You can override it without editing code:

```bash
set OLLAMA_MODEL=llama3:8b
```

## Backend Setup

```bash
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

If `py -3.11` is not available, install 64-bit Python 3.11 or 3.12 from python.org first. Avoid Python 3.14 for this project because some ML dependencies may not provide Windows wheels yet, causing slow or failed source builds.

The backend runs at:

```text
http://localhost:5000
```

Useful endpoints:

- `GET /api/health`
- `POST /api/upload` with multipart form field `file`
- `POST /api/chat` with JSON body `{ "question": "...", "top_k": 4 }`

## Frontend Setup

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at the URL printed by Vite, usually:

```text
http://localhost:5173
```

## Usage

1. Start Ollama with the `llama3:8b` model available.
2. Start the Flask backend.
3. Start the React frontend.
4. Upload one or more PDF, TXT, or DOCX files.
5. Ask questions in the chat panel.
6. Expand source sections under each answer to inspect the retrieved chunks.

## Notes

- Uploaded files and ChromaDB data are stored under `backend/data`.
- The first backend startup may take longer while `sentence-transformers` downloads the embedding model.
- This project uses local models only and does not call paid APIs.
