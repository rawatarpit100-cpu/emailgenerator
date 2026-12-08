import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(
    page_title="Mailcraft | Email Generator",
    page_icon="✉️",
    layout="wide",
)

if "draft" not in st.session_state:
    st.session_state.draft = ""
if "history" not in st.session_state:
    st.session_state.history = []

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f8f7ff 0%, #f4f6fb 55%, #f8fafc 100%);
        color: #172033;
    }
    .block-container { max-width: 1200px; padding-top: 2rem; padding-bottom: 3rem; }
    .hero-card {
        padding: 1.8rem 2rem;
        margin-bottom: 1.5rem;
        border-radius: 22px;
        background: linear-gradient(120deg, #25124d 0%, #5b21b6 58%, #7c3aed 100%);
        box-shadow: 0 18px 42px rgba(76, 29, 149, 0.18);
    }
    .hero-kicker { color: #ddd6fe; font-size: .8rem; font-weight: 800; letter-spacing: .12em; }
    .hero-title { margin-top: .35rem; color: white; font-size: clamp(2rem, 5vw, 3rem); font-weight: 850; letter-spacing: -.045em; line-height: 1.1; }
    .hero-subtitle { margin-top: .55rem; color: #ede9fe; font-size: 1.05rem; }
    div[data-testid="stWidgetLabel"], div[data-testid="stWidgetLabel"] p,
    .stTextInput label, .stTextArea label, .stSelectbox label, .stSelectSlider label {
        color: #334155 !important; opacity: 1 !important; font-weight: 650 !important;
    }
    div[data-testid="stForm"] {
        padding: 1.4rem; border: 1px solid #e4e7f0; border-radius: 20px;
        background: rgba(255,255,255,.94); box-shadow: 0 14px 38px rgba(39,28,75,.07);
    }
    div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        border: 1px solid #dfe3ec; border-radius: 11px; background: #fff; color: #172033;
    }
    div[data-testid="stFormSubmitButton"] button, div[data-testid="stDownloadButton"] button {
        min-height: 2.8rem; border: 0; border-radius: 11px; font-weight: 700;
    }
    div[data-testid="stFormSubmitButton"] button {
        background: linear-gradient(90deg, #6d28d9, #8b5cf6); color: white;
    }
    .draft-card { padding: 1rem; border: 1px solid #ddd6fe; border-radius: 16px; background: white; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-kicker">AI EMAIL WRITER</div>
        <div class="hero-title">Write emails with confidence.</div>
        <div class="hero-subtitle">Turn a few notes into a clear, polished draft you can edit.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Writing settings")
    env_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    api_key = st.text_input(
        "Gemini API key",
        value=env_api_key,
        type="password",
        help="Loaded from .env. A key typed here is used only for this session.",
    )
    tone = st.selectbox(
        "Tone",
        ["Professional", "Friendly", "Formal", "Confident", "Persuasive", "Apologetic"],
    )
    length = st.select_slider(
        "Email length",
        options=["Short", "Medium", "Detailed"],
        value="Medium",
    )
    language = st.selectbox(
        "Language",
        ["English", "Hindi", "Hinglish", "Spanish", "French", "German"],
    )
    st.caption("Choose a tone, length, and language before generating.")

    if st.session_state.history:
        st.divider()
        st.subheader("🕘 Recent drafts")
        for item in reversed(st.session_state.history[-5:]):
            label = item["purpose"][:32] + ("…" if len(item["purpose"]) > 32 else "")
            with st.expander(label):
                st.text(item["draft"])
                if st.button("Open this draft", key=f"open_{item['id']}"):
                    st.session_state.draft = item["draft"]
                    st.rerun()

left, right = st.columns([1, 1], gap="large")

with left:
    st.subheader("1 · Email details")
    st.caption("Tell the app who you’re writing to and what you want to say.")

    with st.form("email_form"):
        recipient = st.text_input(
            "Who are you writing to?",
            placeholder="For example: a hiring manager",
        )
        sender = st.text_input(
            "Your name (optional)",
            placeholder="For example: Arpit",
        )
        purpose = st.text_input(
            "What is the email about? *",
            placeholder="For example: following up after a job interview",
        )
        key_points = st.text_area(
            "Details to include (optional)",
            placeholder="Add key points, questions, or anything the email must mention.",
            height=140,
        )
        submitted = st.form_submit_button(
            "✦  Generate email",
            use_container_width=True,
            type="primary",
        )

    if submitted:
        if not purpose.strip():
            st.warning("Please tell us what the email is about.")
        elif not api_key.strip():
            st.error("Add your Gemini API key to .env or the sidebar first.")
        else:
            prompt = f"""Write an email using these details:
Purpose: {purpose.strip()}
Recipient: {recipient.strip() or 'Not specified'}
Sender name: {sender.strip() or 'Not specified'}
Tone: {tone}
Length: {length}
Language: {language}
Details to include: {key_points.strip() or 'None'}

Include a concise subject line, greeting, and sign-off. Return only the email draft.
Do not invent facts or personal details. Use [square-bracket placeholders] for missing specifics."""
            try:
                with st.spinner("Writing your draft..."):
                    client = genai.Client(api_key=api_key.strip())
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                        config=types.GenerateContentConfig(temperature=0.7),
                    )
                generated = (response.text or "").strip()
                if not generated:
                    st.error("The AI returned an empty draft. Please try again.")
                else:
                    st.session_state.draft = generated
                    st.session_state.history.append(
                        {"id": len(st.session_state.history), "purpose": purpose.strip(), "draft": generated}
                    )
                    st.success("Draft ready. You can edit it on the right.")
            except Exception:
                st.error("Could not generate the draft. Check your internet connection and Gemini API key, then try again.")

with right:
    st.subheader("2 · Your email draft")
    st.caption("Edit the draft, copy it, or download it when it looks right.")

    if st.session_state.draft:
        edited = st.text_area(
            "Review and edit your email",
            value=st.session_state.draft,
            height=340,
            key="draft_editor",
        )
        st.download_button(
            "⬇️ Download draft (.txt)",
            data=edited,
            file_name="email-draft.txt",
            mime="text/plain",
            use_container_width=True,
        )
        with st.expander("📋 Copy-friendly view"):
            st.code(edited, language=None)
        if st.button("Clear current draft"):
            st.session_state.draft = ""
            st.session_state.pop("draft_editor", None)
            st.rerun()
    else:
        st.info("Your draft will appear here after you generate it.")
        st.markdown(
            "**Tip:** Include the facts you want mentioned. The app will avoid making up extra details."
        )

st.caption("Review the draft and replace any [placeholders] before sending. This app does not send emails.")
