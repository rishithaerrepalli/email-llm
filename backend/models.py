
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class Email:
    id: str
    sender: str
    subject: str
    body: str
    timestamp: str  # ISO string for simplicity
    category: Optional[str] = None
    action_items: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class PromptConfig:
    categorization_prompt: str
    action_item_prompt: str
    auto_reply_prompt: str


@dataclass
class Draft:
    id: str
    email_id: Optional[str]  # None for brand new emails
    subject: str
    body: str
    created_at: str
    metadata: Dict[str, Any] = field(default_factory=dict)
