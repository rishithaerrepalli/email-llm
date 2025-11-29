
from typing import List, Dict, Any
import json
from .storage import load_mock_inbox, load_prompts, save_processed_inbox
from .llm_client import GeminiClient


def ingest_and_process_inbox() -> List[Dict[str, Any]]:
    emails = load_mock_inbox()
    prompts = load_prompts()
    client = GeminiClient()

    processed = []
    for email in emails:
        email_text = f"From: {email['sender']}\nSubject: {email['subject']}\nBody: {email['body']}"
        # Categorization
        cat_prompt = prompts.categorization_prompt
        cat_result = client.generate([
            "You are an email categorization assistant.",
            f"Instruction: {cat_prompt}",
            "Only respond with a single category string.",
            email_text,
        ])

        # Action item extraction
        act_prompt = prompts.action_item_prompt
        act_result = client.generate([
            "You are an assistant that extracts tasks from emails.",
            f"Instruction: {act_prompt}",
            "Return ONLY valid JSON, no explanation.",
            email_text,
        ])

        # Try to parse JSON, but don't crash if invalid
        try:
            action_items = json.loads(act_result)
        except Exception:
            action_items = []
            act_result = f"[PARSING ERROR] Could not parse JSON from model. Raw output: {act_result}"

        processed.append({
            **email,
            "category": cat_result,
            "action_items": action_items,
            "raw_action_items_output": act_result,
        })

    save_processed_inbox(processed)
    return processed
