
import json
from pathlib import Path
from typing import Dict, Any, List

import streamlit as st

from backend.storage import (
    load_prompts,
    save_prompts,
    load_processed_inbox,
    load_mock_inbox,
)
from backend.ingestion import ingest_and_process_inbox
from backend.agent import (
    summarize_email,
    list_tasks_from_email,
    draft_reply,
    inbox_query,
    save_draft,
)


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def get_inbox() -> List[Dict[str, Any]]:
    # Check if processed inbox exists; otherwise, fall back to raw mock inbox.
    processed = load_processed_inbox()
    if processed:
        return processed
    return load_mock_inbox()


def main():
    st.set_page_config(
        page_title="Prompt-Driven Email Productivity Agent",
        layout="wide",
    )

    st.title("📧 Prompt-Driven Email Productivity Agent")

    st.sidebar.header("⚙️ Prompt Brain Configuration")
    prompts = load_prompts()

    with st.sidebar.form("prompt_brain_form"):
        categorization_prompt = st.text_area(
            "Categorization Prompt",
            value=prompts.categorization_prompt,
            height=120,
        )
        action_item_prompt = st.text_area(
            "Action Item Prompt",
            value=prompts.action_item_prompt,
            height=120,
        )
        auto_reply_prompt = st.text_area(
            "Auto-Reply Draft Prompt",
            value=prompts.auto_reply_prompt,
            height=120,
        )
        if st.form_submit_button("Save Prompts"):
            from backend.models import PromptConfig

            new_prompts = PromptConfig(
                categorization_prompt=categorization_prompt,
                action_item_prompt=action_item_prompt,
                auto_reply_prompt=auto_reply_prompt,
            )
            save_prompts(new_prompts)
            st.success("Prompts saved. Re-run ingestion to apply to inbox.")

    st.sidebar.divider()
    if st.sidebar.button("🔄 Ingest / Reprocess Inbox"):
        with st.spinner("Processing inbox with current prompts..."):
            try:
                ingest_and_process_inbox()
                st.sidebar.success("Inbox processed successfully!")
            except Exception as e:
                st.sidebar.error(f"Ingestion failed: {e}")

    tabs = st.tabs(["📥 Inbox", "🤖 Email Agent", "✍️ Drafts"])

    # Inbox tab
    with tabs[0]:
        st.subheader("Inbox Viewer")
        emails = get_inbox()
        if not emails:
            st.info("No processed inbox found. Load the mock inbox and run ingestion from the sidebar.")
        else:
            # Left: list of emails, Right: details
            col1, col2 = st.columns([2, 3])
            with col1:
                st.write("Emails")
                selected_id = st.selectbox(
                    "Select an email",
                    options=[e["id"] for e in emails],
                    format_func=lambda _id: next(
                        (f"{e['subject']} — {e['sender']}" for e in emails if e["id"] == _id),
                        _id,
                    ),
                )
            with col2:
                selected = next(e for e in emails if e["id"] == selected_id)
                st.markdown(f"**From:** {selected['sender']}")
                st.markdown(f"**Subject:** {selected['subject']}")
                st.markdown(f"**Timestamp:** {selected['timestamp']}")
                st.markdown(f"**Category:** `{selected.get('category', 'Unknown')}`")
                st.markdown("**Body:**")
                st.write(selected["body"])
                if selected.get("action_items"):
                    st.markdown("**Action Items (parsed JSON):**")
                    st.json(selected["action_items"])

    # Email Agent tab
    with tabs[1]:
        st.subheader("Email Agent Chat")
        emails = get_inbox()
        if not emails:
            st.info("No emails available yet. Please ingest the inbox first.")
        else:
            col1, col2 = st.columns([2, 3])
            with col1:
                st.write("Select email for context")
                selected_id_agent = st.selectbox(
                    "Email",
                    options=[e["id"] for e in emails],
                    format_func=lambda _id: next(
                        (f"{e['subject']} — {e['sender']}" for e in emails if e["id"] == _id),
                        _id,
                    ),
                )
                selected_email = next(e for e in emails if e["id"] == selected_id_agent)
                st.markdown(f"**From:** {selected_email['sender']}")
                st.markdown(f"**Subject:** {selected_email['subject']}")
                st.markdown(f"**Category:** `{selected_email.get('category', 'Unknown')}`")

            with col2:
                st.markdown("#### Quick Actions")
                col_a, col_b, col_c = st.columns(3)
                summary_response = None
                tasks_response = None
                draft_body = None

                if col_a.button("Summarize this email"):
                    with st.spinner("Summarizing email..."):
                        summary_response = summarize_email(selected_email)
                if col_b.button("What tasks do I need to do?"):
                    with st.spinner("Extracting tasks..."):
                        tasks_response = list_tasks_from_email(selected_email)
                user_tone_instruction = st.text_input(
                    "Custom tone or extra instructions for reply (optional)",
                    placeholder="E.g., sound friendly and casual",
                )
                if col_c.button("Draft reply"):
                    with st.spinner("Drafting reply..."):
                        draft_body = draft_reply(selected_email, user_tone_instruction)

                if summary_response:
                    st.markdown("**Summary:**")
                    st.write(summary_response)
                if tasks_response:
                    st.markdown("**Tasks:**")
                    st.write(tasks_response)
                if draft_body:
                    st.markdown("**Draft Reply (Body Only):**")
                    st.write(draft_body)
                    if st.button("Save this as draft"):
                        subject = "Re: " + selected_email["subject"]
                        draft_id = save_draft(
                            email_id=selected_email["id"],
                            subject=subject,
                            body=draft_body,
                            metadata={
                                "source": "agent_reply",
                                "category": selected_email.get("category"),
                            },
                        )
                        st.success(f"Draft saved locally with ID: {draft_id}")

                st.divider()
                st.markdown("#### Ask general inbox questions")
                inbox_query_text = st.text_input(
                    "Ask things like 'Show me all urgent emails' or 'Which emails are about project X?'"
                )
                if st.button("Ask Inbox Agent"):
                    with st.spinner("Thinking over your inbox..."):
                        answer = inbox_query(emails, inbox_query_text)
                    st.markdown("**Agent Answer:**")
                    st.write(answer)

    # Drafts tab
    with tabs[2]:
        from backend.storage import load_drafts, save_drafts

        st.subheader("Draft Management")
        drafts = load_drafts()
        if not drafts:
            st.info("No drafts saved yet.")
        else:
            draft_ids = [d["id"] for d in drafts]
            selected_draft_id = st.selectbox(
                "Select a draft",
                options=draft_ids,
                format_func=lambda _id: next(
                    (f"{d['subject']} ({_id[:8]}...)" for d in drafts if d["id"] == _id),
                    _id,
                ),
            )
            selected_draft = next(d for d in drafts if d["id"] == selected_draft_id)

            st.markdown(f"**Draft ID:** `{selected_draft['id']}`")
            subject = st.text_input("Subject", value=selected_draft["subject"])
            body = st.text_area("Body", value=selected_draft["body"], height=200)

            if st.button("Update Draft"):
                # Persist edits
                for d in drafts:
                    if d["id"] == selected_draft_id:
                        d["subject"] = subject
                        d["body"] = body
                        break
                save_drafts(drafts)
                st.success("Draft updated (still stored locally, not sent).")

            st.markdown("**Metadata (JSON):**")
            st.json(selected_draft.get("metadata", {}))
            st.caption("Note: This app never sends emails. All drafts stay local for your review.")


if __name__ == "__main__":
    main()
