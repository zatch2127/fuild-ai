import uuid
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from app.schemas import ConversationContext, ConversationMessage


class ConversationMemory:
    def __init__(self, max_history: int = 10, ttl_minutes: int = 60):
        self.conversations: Dict[str, ConversationContext] = {}
        self.last_accessed: Dict[str, datetime] = {}
        self.max_history = max_history
        self.ttl = timedelta(minutes=ttl_minutes)
        self.lock = threading.Lock()
        self._start_cleanup_thread()

    def _start_cleanup_thread(self) -> None:
        def cleanup():
            while True:
                self._evict_expired()
                threading.Event().wait(60)
        t = threading.Thread(target=cleanup, daemon=True)
        t.start()

    def _evict_expired(self) -> None:
        now = datetime.now()
        with self.lock:
            expired = [
                cid for cid, last in self.last_accessed.items()
                if now - last > self.ttl
            ]
            for cid in expired:
                self.conversations.pop(cid, None)
                self.last_accessed.pop(cid, None)

    def get_or_create(self, conversation_id: Optional[str] = None) -> ConversationContext:
        with self.lock:
            if conversation_id and conversation_id in self.conversations:
                self.last_accessed[conversation_id] = datetime.now()
                return self.conversations[conversation_id]
            new_id = conversation_id or str(uuid.uuid4())
            context = ConversationContext(conversation_id=new_id)
            self.conversations[new_id] = context
            self.last_accessed[new_id] = datetime.now()
            return context

    def add_message(self, conversation_id: str, role: str, content: str) -> None:
        with self.lock:
            if conversation_id not in self.conversations:
                self.get_or_create(conversation_id)
            ctx = self.conversations[conversation_id]
            ctx.messages.append(ConversationMessage(role=role, content=content))
            self.last_accessed[conversation_id] = datetime.now()
            if len(ctx.messages) > self.max_history * 2:
                ctx.messages = ctx.messages[-(self.max_history * 2):]

    def get_recent_context(self, conversation_id: str, n: int = 4) -> str:
        with self.lock:
            if conversation_id not in self.conversations:
                return ""
            ctx = self.conversations[conversation_id]
            recent = ctx.messages[-n:]
            return "\n".join([f"{m.role}: {m.content}" for m in recent])

    def get_entity(self, conversation_id: str, key: str) -> Any:
        with self.lock:
            if conversation_id not in self.conversations:
                return None
            return self.conversations[conversation_id].extracted_entities.get(key)

    def set_entity(self, conversation_id: str, key: str, value: Any) -> None:
        with self.lock:
            if conversation_id not in self.conversations:
                self.get_or_create(conversation_id)
            self.conversations[conversation_id].extracted_entities[key] = value
            self.last_accessed[conversation_id] = datetime.now()

    def has_context_for(self, conversation_id: str, entity_key: str) -> bool:
        return self.get_entity(conversation_id, entity_key) is not None

    def delete(self, conversation_id: str) -> bool:
        with self.lock:
            if conversation_id in self.conversations:
                del self.conversations[conversation_id]
                self.last_accessed.pop(conversation_id, None)
                return True
            return False

    def get_active_count(self) -> int:
        with self.lock:
            return len(self.conversations)


memory = ConversationMemory(ttl_minutes=60)
