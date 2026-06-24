import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from collections import defaultdict
import threading


class AuditLogger:
    def __init__(self):
        self.logger = logging.getLogger("audit")
        self.logger.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        ))
        self.logger.addHandler(handler)
        self.lock = threading.Lock()
        self.events: List[Dict[str, Any]] = []

    def log(self, event_type: str, details: Dict[str, Any], conversation_id: Optional[str] = None) -> None:
        entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "conversation_id": conversation_id,
            "details": details,
        }
        with self.lock:
            self.events.append(entry)
            if len(self.events) > 1000:
                self.events = self.events[-1000:]
        self.logger.info(f"[{event_type}] conv={conversation_id} | {details}")

    def get_recent(self, n: int = 50) -> List[Dict[str, Any]]:
        with self.lock:
            return self.events[-n:]


class MetricsCollector:
    def __init__(self):
        self.lock = threading.Lock()
        self.request_count = 0
        self.intent_counts: Dict[str, int] = defaultdict(int)
        self.action_counts: Dict[str, int] = defaultdict(int)
        self.error_count = 0
        self.total_response_time_ms = 0
        self.conversation_count = 0

    def record_request(self, intent: str, action: Optional[str], response_time_ms: float, error: bool = False) -> None:
        with self.lock:
            self.request_count += 1
            self.intent_counts[intent] += 1
            if action:
                self.action_counts[action] += 1
            if error:
                self.error_count += 1
            self.total_response_time_ms += response_time_ms

    def record_conversation(self) -> None:
        with self.lock:
            self.conversation_count += 1

    def get_metrics(self) -> Dict[str, Any]:
        with self.lock:
            avg_time = (
                self.total_response_time_ms / self.request_count
                if self.request_count > 0
                else 0
            )
            return {
                "total_requests": self.request_count,
                "total_errors": self.error_count,
                "total_conversations": self.conversation_count,
                "avg_response_time_ms": round(avg_time, 2),
                "intent_distribution": dict(self.intent_counts),
                "action_distribution": dict(self.action_counts),
            }


audit = AuditLogger()
metrics = MetricsCollector()
