
# Prompt-Driven Email Productivity Agent

This project implements a **prompt-driven email productivity agent** that works on a mock inbox and uses **Gemini (Google Generative AI) free API** for all LLM-powered features.

## 1. Features & Architecture

### Core Features

- Load a mock inbox (JSON with 10 sample emails).
- Run **LLM-powered ingestion**:
  - Email categorization (Important / Newsletter / Spam / To-Do).
  - Action item extraction (JSON tasks).
- Configure and persist **Prompt Brain**:
  - Categorization prompt.
  - Action-item extraction prompt.
  - Auto-reply drafting prompt.
- **Email Agent Chat**:
  - Summarize a selected email.
  - Ask “What tasks do I need to do?”.
  - Draft replies based on a user tone instruction.
  - Ask general inbox questions (“Show me all urgent emails”).
- **Draft Generation Agent**:
  - Save drafts locally (never sends email).
  - Edit and manage saved drafts.

### Prompt-Driven Design

All LLM calls use user-configurable prompts stored in `data/prompts.json`. Changing the prompts changes the agent’s behavior without touching code.

### Tech Stack

- **Frontend/UI**: [Streamlit](https://streamlit.io/)
- **Backend**: Python modules under `backend/`
- **LLM**: Gemini (Google Generative AI) via `google-generativeai` library
- **Storage**: Local JSON files in `data/` (mock inbox, prompts, processed inbox, drafts)

---

## 2. Setup Instructions

### Prerequisites

- Python 3.10+ recommended
- A free Gemini API key from Google AI Studio

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>.git
cd email_productivity_agent
```

(If you unzip the provided archive, just `cd` into the extracted folder.)

### Step 2: Create and Activate a Virtual Environment (optional but recommended)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Gemini API Key

Get your key from **Google AI Studio** (not from Cloud Console).

Then set the environment variable:

#### Windows (PowerShell)

```powershell
setx GEMINI_API_KEY "your_api_key_here"
# Close and reopen the terminal so the new variable is picked up
```

#### macOS / Linux (bash/zsh)

```bash
export GEMINI_API_KEY="your_api_key_here"
```

You can verify it with:

```bash
python -c "import os; print(os.getenv('GEMINI_API_KEY'))"
```

---

## 3. How to Run the UI and Backend

The backend is imported directly by the Streamlit app; there is a single entrypoint:

```bash
streamlit run app.py
```

This opens the web UI in your browser (usually at `http://localhost:8501`).

---

## 4. How to Load the Mock Inbox

The mock inbox is provided at:

- `data/mock_inbox.json`

By default, the app uses the processed inbox from:

- `data/processed_inbox.json`

### To load & process the mock inbox:

1. Start the app: `streamlit run app.py`
2. In the **left sidebar**, click **“🔄 Ingest / Reprocess Inbox”**.
3. The backend will:
   - Read `mock_inbox.json`
   - Use your current prompts to:
     - Categorize each email
     - Extract action items
   - Save the processed result to `data/processed_inbox.json`
4. The **Inbox** tab will now show:
   - Sender, subject, timestamp, category
   - Body and extracted action items (if any)

---

## 5. How to Configure Prompts (“Prompt Brain”)

In the left sidebar, you’ll see **“⚙️ Prompt Brain Configuration”** with three text areas:

- **Categorization Prompt**
- **Action Item Prompt**
- **Auto-Reply Draft Prompt**

Edit these instructions as you like and click **“Save Prompts”**.

> Important: To apply updated prompts to your inbox categorization and action extraction, click **“🔄 Ingest / Reprocess Inbox”** again.

The prompts are persisted to `data/prompts.json`.

---

## 6. Usage Examples

### 6.1 Email Ingestion & Categorization

1. Open the app.
2. Save or adjust your prompts.
3. Click **“🔄 Ingest / Reprocess Inbox”**.
4. Go to the **Inbox** tab:
   - Pick an email from the dropdown.
   - See **Category** and **Action Items**.

### 6.2 Email Agent – Summaries, Tasks, and Replies

1. Go to the **Email Agent** tab.
2. Choose an email from the dropdown on the left.
3. On the right:
   - Click **“Summarize this email”** for a short summary.
   - Click **“What tasks do I need to do?”** to list tasks.
   - Enter a custom tone like _“Be friendly and informal”_.
   - Click **“Draft reply”** to generate a reply body.
   - Optionally, click **“Save this as draft”** to store the draft with subject `Re: <original subject>`.

### 6.3 General Inbox Questions

At the bottom of the **Email Agent** tab:

- Type a query like:
  - “Show me all urgent emails.”
  - “Which emails are about project X?”
  - “Which emails are newsletters?”
- Click **“Ask Inbox Agent”** to get an answer that refers to email IDs.

### 6.4 Draft Management

1. Go to the **Drafts** tab.
2. Select a draft by its ID/subject.
3. Edit the **Subject** and **Body**.
4. Click **“Update Draft”** to persist the changes.

> Note: Drafts are stored locally in `data/drafts.json`. The app **never sends** emails.

---

## 7. Files & Modules Overview

- `app.py`  
  Streamlit UI:
  - Sidebar for prompt configuration and ingestion.
  - Tabs for Inbox, Email Agent, and Drafts.
- `backend/models.py`  
  Dataclasses for Email, PromptConfig, Draft.
- `backend/storage.py`  
  JSON-based storage for prompts, drafts, mock inbox, processed inbox.
- `backend/llm_client.py`  
  Thin wrapper around Gemini (`google-generativeai`) with `GEMINI_API_KEY`.
- `backend/ingestion.py`  
  Pipeline:
  - Load mock inbox
  - Run categorization + action extraction prompts per email
  - Save processed inbox
- `backend/agent.py`  
  Email-level and inbox-level agent logic:
  - Summarize email
  - List tasks
  - Draft reply
  - Inbox query
  - Save draft
- `data/mock_inbox.json`  
  Mock inbox with 10 sample emails (meeting requests, newsletters, spam, tasks, project updates).
- `data/prompts.json`  
  Default prompt templates, editable via UI.
- `data/drafts.json`  
  Stored drafts (starts as empty `[]`).
- `data/processed_inbox.json`  
  Processed emails (populated after ingestion).
- `requirements.txt`  
  Python dependencies.

---

## 8. Safety & Robustness

- All LLM calls are wrapped in a helper class that:
  - Raises a clear error if `GEMINI_API_KEY` is missing.
  - Returns a readable error string if the LLM call itself fails.
- Action-item extraction JSON is parsed safely:
  - If parsing fails, the raw output is preserved in `raw_action_items_output`.
  - The app won’t crash; it simply shows an empty list for `action_items`.
- Drafts are **only** written to `data/drafts.json`.
  - There is no integration with any real email-sending service.

---

## 9. Demo Video (How to Record)

When you’re ready to record your 5–10 minute demo:

1. Start screen recording.
2. Show:
   - App startup (`streamlit run app.py`).
   - The **Prompt Brain** panel (editing and saving prompts).
   - Clicking **“🔄 Ingest / Reprocess Inbox”**.
   - The **Inbox** tab showing categories and action items.
   - The **Email Agent** tab:
     - Summarizing an email.
     - Extracting tasks.
     - Drafting a reply and saving as a draft.
     - Asking a general inbox query like “Show me all urgent emails”.
   - The **Drafts** tab where you edit and update drafts.
3. Stop and save the video file as your demo.

That’s it! This project satisfies the assignment’s functional, architectural, and UX requirements while showcasing a clear prompt-driven design using Gemini.
