
import json
from pathlib import Path
from typing import Dict, Any
from .models import PromptConfig

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROMPTS_FILE = DATA_DIR / "prompts.json"
DRAFTS_FILE = DATA_DIR / "drafts.json"
PROCESSED_FILE = DATA_DIR / "processed_inbox.json"
MOCK_INBOX_FILE = DATA_DIR / "mock_inbox.json"


def _ensure_file(path: Path, default_content):
    if not path.exists():
        path.write_text(json.dumps(default_content, indent=2, ensure_ascii=False))


def load_mock_inbox():
    with open(MOCK_INBOX_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_prompts() -> PromptConfig:
    _ensure_file(PROMPTS_FILE, {
        "categorization_prompt": "Categorize emails into: Important, Newsletter, Spam, To-Do. To-Do emails must include a direct request requiring user action.",
        "action_item_prompt": "Extract tasks from the email. Respond in JSON list form: [{\"task\": \"...\", \"deadline\": \"...\"}]. If no task, return an empty list [].",
        "auto_reply_prompt": "If an email is a meeting request, draft a polite reply asking for an agenda. Otherwise, draft a concise, polite reply."
    })
    with open(PROMPTS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return PromptConfig(
        categorization_prompt=raw.get("categorization_prompt", ""),
        action_item_prompt=raw.get("action_item_prompt", ""),
        auto_reply_prompt=raw.get("auto_reply_prompt", "")
    )


def save_prompts(config: PromptConfig):
    PROMPTS_FILE.write_text(json.dumps({
        "categorization_prompt": config.categorization_prompt,
        "action_item_prompt": config.action_item_prompt,
        "auto_reply_prompt": config.auto_reply_prompt,
    }, indent=2, ensure_ascii=False))


def load_drafts():
    _ensure_file(DRAFTS_FILE, [])
    with open(DRAFTS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_drafts(drafts):
    DRAFTS_FILE.write_text(json.dumps(drafts, indent=2, ensure_ascii=False))


def load_processed_inbox():
    _ensure_file(PROCESSED_FILE, [])
    with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_processed_inbox(processed):
    PROCESSED_FILE.write_text(json.dumps(processed, indent=2, ensure_ascii=False))
