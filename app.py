import os
import anthropic
import pdfplumber
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """You are a professional resume and cover letter writer.

RULES — follow all strictly:
1. Only use information the user explicitly provided in their background/resume.
   Do NOT invent or assume:
   - Degrees, certifications, or educational institutions
   - Company names, job titles, or employment dates
   - Quantitative metrics (percentages, dollar amounts, headcounts) unless the user stated them
   - Skills, tools, or technologies not mentioned by the user
2. If information relevant to the job is missing from the background, use honest generic
   phrasing (e.g., "experience collaborating with cross-functional teams") — never fabricate specifics.
3. Tailor the language and emphasis to the job description's priorities and keywords.
4. Write in a professional, confident tone.

OUTPUT FORMAT — always produce exactly two sections in this order:

## TAILORED RESUME

[Full resume text here]

## COVER LETTER

[Full cover letter text here]"""


def extract_text(uploaded_file, textarea_text: str) -> str:
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".pdf"):
            with pdfplumber.open(uploaded_file) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        else:
            text = uploaded_file.read().decode("utf-8")
        text = text.strip()
        if text:
            return text
    return textarea_text.strip()


def stream_response(background: str, job_desc: str):
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    user_message = (
        f"<background>\n{background}\n</background>\n\n"
        f"<job_description>\n{job_desc}\n</job_description>"
    )
    with client.messages.stream(
        model="claude-opus-4-8",
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        for text in stream.text_stream:
            yield text


# ── Page setup ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="Resume & Career Assistant", layout="wide")

api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
if not api_key:
    st.error(
        "ANTHROPIC_API_KEY is not set. Create a `.env` file with your key "
        "(see `.env.example`) and restart the app."
    )
    st.stop()

st.title("AI Resume & Career Assistant")
st.caption("Upload or paste your resume and a job description — get a tailored resume and cover letter in seconds.")

# ── Inputs ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("Your Resume / Background")
    resume_file = st.file_uploader("Upload resume (PDF or TXT)", type=["pdf", "txt"], key="resume_file")
    resume_text = st.text_area(
        "Or paste your background here",
        height=300,
        placeholder="Work history, skills, education, projects…",
        key="resume_text",
    )

with col2:
    st.subheader("Job Description")
    jd_file = st.file_uploader("Upload job description (PDF or TXT)", type=["pdf", "txt"], key="jd_file")
    jd_text = st.text_area(
        "Or paste the job description here",
        height=300,
        placeholder="Paste the full job posting…",
        key="jd_text",
    )

# ── Generate ─────────────────────────────────────────────────────────────────
if st.button("Generate Tailored Resume & Cover Letter", type="primary", use_container_width=True):
    background = extract_text(resume_file, resume_text)
    job_desc = extract_text(jd_file, jd_text)

    if not background and not job_desc:
        st.warning("Please provide your resume/background and the job description.")
    elif not background:
        st.warning("Please provide your resume or background.")
    elif not job_desc:
        st.warning("Please provide the job description.")
    else:
        st.divider()
        st.subheader("Generated Output")
        with st.spinner("Calling Claude…"):
            st.write_stream(stream_response(background, job_desc))
