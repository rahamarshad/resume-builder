# Resume Builder — CLAUDE.md

## What this app does
Single-page Streamlit app that takes a user's resume/background and a job description, then streams a tailored resume + cover letter via Claude Opus 4.8.

## Running the app
```bash
pip install -r requirements.txt
# Set ANTHROPIC_API_KEY in .env (see .env.example)
streamlit run app.py
```

## Key files
| File | Purpose |
|------|---------|
| `app.py` | Entire application — UI, PDF extraction, Claude streaming |
| `requirements.txt` | Python dependencies (unpinned) |
| `.env.example` | Template for required env vars |

## Architecture
- **Single file**: All logic lives in `app.py` (~116 lines). No separate modules.
- **No database**: Stateless — each button click is a fresh API call.
- **Streaming**: Uses `client.messages.stream` + `st.write_stream` for real-time output.

## Environment variables
| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key — get one at console.anthropic.com |

## Model
`claude-opus-4-8` via `anthropic` Python SDK. Max tokens: 4096.

## Key functions
- `extract_text(uploaded_file, textarea_text)` — returns text from PDF/TXT upload or falls back to textarea
- `stream_response(background, job_desc)` — yields streamed text chunks from Claude

## System prompt constraints
The system prompt enforces strict anti-hallucination rules: Claude may only use information explicitly provided in the user's background. It will never invent degrees, employers, metrics, or skills.
