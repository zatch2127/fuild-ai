from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000, description="User question")
    conversation_id: Optional[str] = Field(None, description="Conversation ID for continuing a thread")


class ActionResponse(BaseModel):
    action_taken: str
    details: Dict[str, Any]


class AssistantResponse(BaseModel):
    answer: str
    action: Optional[ActionResponse] = None
    conversation_id: str


class IntentType(str, Enum):
    EMPLOYEE_LOOKUP = "employee_lookup"
    CREATE_TICKET = "create_ticket"
    SALES_REPORT = "sales_report"
    GENERAL = "general"
    UNKNOWN = "unknown"


class ConversationMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ConversationContext(BaseModel):
    conversation_id: str
    messages: List[ConversationMessage] = []
    extracted_entities: Dict[str, Any] = {}
