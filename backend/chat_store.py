from datetime import datetime, timezone
from uuid import uuid4


chats = {}


def list_chats():
    return [
        {
            "id": chat["id"],
            "title": chat["title"],
            "message_count": len(chat["messages"]),
            "created_at": chat["created_at"],
            "updated_at": chat["updated_at"],
        }
        for chat in sorted(
            chats.values(),
            key=lambda item: item["updated_at"],
            reverse=True,
        )
    ]


def create_chat(title="New Chat"):
    chat_id = str(uuid4())
    now = _now()
    chat = {
        "id": chat_id,
        "title": title,
        "messages": [],
        "created_at": now,
        "updated_at": now,
    }
    chats[chat_id] = chat
    return chat


def get_chat(chat_id):
    return chats.get(chat_id)


def add_message(chat_id, message):
    chat = get_chat(chat_id)
    if not chat:
        return None

    chat["messages"].append(message)
    if chat["title"] == "New Chat" and message.get("role") == "user":
        chat["title"] = _make_title(message.get("content", ""))
    chat["updated_at"] = _now()
    return chat


def _make_title(content):
    title = " ".join(content.strip().split())
    if not title:
        return "New Chat"
    return title[:42] + "..." if len(title) > 42 else title


def _now():
    return datetime.now(timezone.utc).isoformat()
