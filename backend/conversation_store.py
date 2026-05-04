from datetime import datetime, timezone
from uuid import uuid4


conversations = {}


def create_conversation(title="New Conversation"):
    conversation_id = str(uuid4())
    conversation = {
        "id": conversation_id,
        "title": title,
        "messages": [],
        "selected_document": None,
        "created_at": _now(),
    }
    conversations[conversation_id] = conversation
    return conversation


def list_conversations():
    return [
        {
            "id": conversation["id"],
            "title": conversation["title"],
            "selected_document": conversation.get("selected_document"),
            "created_at": conversation["created_at"],
        }
        for conversation in conversations.values()
    ]


def get_conversation(conversation_id):
    return conversations.get(conversation_id)


def append_message(conversation_id, role, content):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return None

    message = {"role": role, "content": content}
    conversation["messages"].append(message)

    if role == "user" and conversation["title"] == "New Conversation":
        conversation["title"] = make_title(content)

    return message


def set_selected_document(conversation_id, document):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return None

    conversation["selected_document"] = document or None
    return conversation


def make_title(content):
    words = content.strip().split()
    if not words:
        return "New Conversation"
    return " ".join(words[:6])


def _now():
    return datetime.now(timezone.utc).isoformat()
