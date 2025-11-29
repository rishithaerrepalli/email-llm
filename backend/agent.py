
from typing import Dict, Any, List
from datetime import datetime
import uuid
from .llm_client import GeminiClient
from .storage import load_prompts, load_drafts, save_drafts


def summarize_email(email: Dict[str, Any]) -> str:
    client = GeminiClient()
    prompts = load_prompts()
    email_text = f"From: {email['sender']}\nSubject: {email['subject']}\nBody: {email['body']}"
    return client.generate([
        "Summarize the following email in 3-5 bullet points.",
        email_text,
    ])


def list_tasks_from_email(email: Dict[str, Any]) -> str:
    client = GeminiClient()
    prompts = load_prompts()
    email_text = f"From: {email['sender']}\nSubject: {email['subject']}\nBody: {email['body']}"
    return client.generate([
        "You are helping the user understand tasks they need to do from this email.",
        f"Use this action-item extraction guideline: {prompts.action_item_prompt}",
        email_text,
    ])


def draft_reply(email: Dict[str, Any], user_instruction: str = "") -> str:
    client = GeminiClient()
    prompts = load_prompts()
    email_text = f"From: {email['sender']}\nSubject: {email['subject']}\nBody: {email['body']}"

    return client.generate([
        "You are an email drafting assistant.",
        f"Follow this auto-reply drafting instruction: {prompts.auto_reply_prompt}",
        "User specific instructions (tone, details):",
        user_instruction or "Use a neutral, professional, concise tone.",
        "Now draft a reply email body to the following thread:",
        email_text,
    ], temperature=0.5)


def inbox_query(emails: List[Dict[str, Any]], query: str) -> str:
    client = GeminiClient()
    # Provide compact info to the model
    formatted = []
    for e in emails:
        formatted.append(
            f"[ID: {e['id']}] From: {e['sender']} | Subject: {e['subject']} | Category: {e.get('category', '')} | Body: {e['body']}"
        )
    inbox_text = "\n\n".join(formatted)
    return client.generate([
        "You are an AI assistant that helps the user work through their inbox.",
        "You will receive a list of emails with IDs and a natural language query.",
        "Use the email list to answer the query. When referencing emails, use their IDs.",
        "Emails:",
        inbox_text,
        "User query:",
        query,
    ], temperature=0.4)


def save_draft(email_id: str, subject: str, body: str, metadata: Dict[str, Any] = None):
    metadata = metadata or {}
    drafts = load_drafts()
    draft_id = str(uuid.uuid4())
    drafts.append({
        "id": draft_id,
        "email_id": email_id,
        "subject": subject,
        "body": body,
        "created_at": datetime.utcnow().isoformat() + "Z",
        "metadata": metadata,
    })
    save_drafts(drafts)
    return draft_id
