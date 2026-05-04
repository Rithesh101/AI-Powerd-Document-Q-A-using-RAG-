from pathlib import Path

from flask import Blueprint, jsonify, request
from werkzeug.utils import secure_filename

from config import ALLOWED_EXTENSIONS, TOP_K, UPLOAD_DIR, ensure_directories
from chat_store import add_message, create_chat, get_chat, list_chats
from conversation_store import (
    append_message,
    create_conversation,
    get_conversation,
    list_conversations,
    set_selected_document,
)
from ollama_client import OllamaError
from rag_pipeline import answer_question, ingest_document


api = Blueprint("api", __name__)
ensure_directories()


@api.get("/health")
def health():
    return jsonify({"status": "ok"})


@api.post("/upload")
def upload_document():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Uploaded file has no filename"}), 400

    filename = secure_filename(file.filename)
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Only PDF, TXT, and DOCX files are supported"}), 400

    file_path = UPLOAD_DIR / filename
    file.save(file_path)
    file_url = f"/static/uploads/{filename}"
    file_path_metadata = f"static/uploads/{filename}"

    result = ingest_document(
        file_path,
        filename,
        file_url=file_url,
        file_path_metadata=file_path_metadata,
    )
    return jsonify(result), 201


@api.get("/chats")
def get_chats():
    return jsonify({"chats": list_chats()})


@api.post("/conversations")
def start_conversation():
    conversation = create_conversation()
    return jsonify({"id": conversation["id"]}), 201


@api.get("/conversations")
def get_conversations():
    return jsonify({"conversations": list_conversations()})


@api.get("/conversations/<conversation_id>")
def get_conversation_by_id(conversation_id):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return jsonify({"error": "Conversation not found"}), 404
    return jsonify(
        {
            "id": conversation["id"],
            "title": conversation["title"],
            "messages": conversation["messages"],
            "selected_document": conversation.get("selected_document"),
            "created_at": conversation["created_at"],
        }
    )


@api.post("/conversations/<conversation_id>/set-document")
def set_conversation_document(conversation_id):
    payload = request.get_json(silent=True) or {}
    document = (payload.get("document") or "").strip() or None
    conversation = set_selected_document(conversation_id, document)
    if not conversation:
        return jsonify({"error": "Conversation not found"}), 404
    return jsonify(
        {
            "id": conversation["id"],
            "title": conversation["title"],
            "selected_document": conversation.get("selected_document"),
        }
    )


@api.post("/conversations/<conversation_id>/chat")
def chat_in_conversation(conversation_id):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return jsonify({"error": "Conversation not found"}), 404

    payload = request.get_json(silent=True) or {}
    user_message = (
        payload.get("message")
        or payload.get("content")
        or payload.get("question")
        or ""
    ).strip()
    top_k = int(payload.get("top_k") or TOP_K)
    selected_document = conversation.get("selected_document")

    if not user_message:
        return jsonify({"error": "Message is required"}), 400

    append_message(conversation_id, "user", user_message)

    try:
        result = answer_question(
            user_message,
            top_k=top_k,
            selected_document=selected_document,
        )
    except OllamaError as exc:
        return jsonify({"error": str(exc)}), 502

    append_message(conversation_id, "assistant", result["answer"])

    return jsonify(
        {
            "conversation_id": conversation_id,
            "response": result["answer"],
            "sources": result["sources"],
            "messages": conversation["messages"],
            "title": conversation["title"],
            "selected_document": conversation.get("selected_document"),
        }
    )


@api.post("/chats")
def start_chat():
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "New Chat").strip() or "New Chat"
    return jsonify(create_chat(title)), 201


@api.get("/chats/<chat_id>")
def get_chat_by_id(chat_id):
    chat = get_chat(chat_id)
    if not chat:
        return jsonify({"error": "Chat not found"}), 404
    return jsonify(chat)


@api.post("/chats/<chat_id>/messages")
def add_chat_message(chat_id):
    chat = get_chat(chat_id)
    if not chat:
        return jsonify({"error": "Chat not found"}), 404

    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    top_k = int(payload.get("top_k") or TOP_K)
    selected_document = (payload.get("selected_document") or "").strip() or None

    if not question:
        return jsonify({"error": "Question is required"}), 400

    user_message = {"role": "user", "content": question}
    add_message(chat_id, user_message)

    try:
        result = answer_question(
            question,
            top_k=top_k,
            selected_document=selected_document,
        )
    except OllamaError as exc:
        return jsonify({"error": str(exc)}), 502

    assistant_message = {
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"],
    }
    updated_chat = add_message(chat_id, assistant_message)
    return jsonify(updated_chat)


@api.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    question = (payload.get("question") or "").strip()
    top_k = int(payload.get("top_k") or TOP_K)
    selected_document = (payload.get("selected_document") or "").strip() or None

    if not question:
        return jsonify({"error": "Question is required"}), 400

    try:
        result = answer_question(
            question,
            top_k=top_k,
            selected_document=selected_document,
        )
        return jsonify(result)
    except OllamaError as exc:
        return jsonify({"error": str(exc)}), 502
