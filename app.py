"""AI Text Summariser — Streamlit web application."""

import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from summariser import summarise
from utils import (
    clean_text,
    extract_text_from_pdf,
    reading_time_minutes,
    reading_time_seconds,
    truncate_for_api,
    word_count,
)

load_dotenv()

st.set_page_config(
    page_title="AI Text Summariser",
    page_icon="📝",
    layout="wide",
)

MIN_CHARS = 100
MAX_HISTORY = 5

LENGTH_OPTIONS = ["Short", "Medium", "Detailed"]
LANGUAGE_OPTIONS = ["English", "Hindi", "Spanish", "French", "German"]
MODEL_OPTIONS = ["gpt-4o-mini", "gpt-4o"]


def _init_session_state() -> None:
    """Initialise session state defaults."""
    defaults = {
        "input_text": "",
        "history": [],
        "last_result": None,
        "last_original_text": "",
        "show_copy_block": False,
        "file_upload_key": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _reset_inputs() -> None:
    """Clear all user inputs and the latest result."""
    st.session_state.input_text = ""
    st.session_state.last_result = None
    st.session_state.last_original_text = ""
    st.session_state.show_copy_block = False
    st.session_state.file_upload_key += 1


def _format_summary_markdown(result: dict) -> str:
    """Build a Markdown export string from a summary result."""
    lines = [f"**TL;DR:** {result.get('tldr', '')}", "", "## Bullet Summary"]
    for i, bullet in enumerate(result.get("bullets", []), start=1):
        lines.append(f"{i}. {bullet}")
    themes = result.get("themes", [])
    if themes:
        lines.extend(["", "## Key Themes", ", ".join(themes)])
    return "\n".join(lines)


def _format_summary_plain(result: dict) -> str:
    """Build a plain-text export string from a summary result."""
    lines = [f"TL;DR: {result.get('tldr', '')}", "", "Bullet Summary:"]
    for i, bullet in enumerate(result.get("bullets", []), start=1):
        lines.append(f"  {i}. {bullet}")
    themes = result.get("themes", [])
    if themes:
        lines.extend(["", f"Key Themes: {', '.join(themes)}"])
    return "\n".join(lines)


def _add_to_history(original_text: str, result: dict, settings: dict) -> None:
    """Store a summary in session history (max 5 entries)."""
    entry = {
        "title": original_text[:50] + ("…" if len(original_text) > 50 else ""),
        "original_text": original_text,
        "result": result,
        "settings": settings,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    st.session_state.history.insert(0, entry)
    st.session_state.history = st.session_state.history[:MAX_HISTORY]


def _render_output(result: dict, original_text: str) -> None:
    """Render the summarisation output section."""
    st.subheader("📋 Summary Output")

    if result.get("parse_failed"):
        st.warning(
            "Could not parse structured JSON from the API. "
            "Showing raw response below."
        )

    st.info(f"⚡ **TL;DR**\n\n{result.get('tldr', 'N/A')}")

    st.markdown("#### 📌 Bullet-Point Summary")
    bullets = result.get("bullets", [])
    if bullets:
        bullet_md = "\n".join(
            f"{i}. {b}" for i, b in enumerate(bullets, start=1)
        )
        st.markdown(bullet_md)
    else:
        st.markdown("_No bullet points returned._")

    themes = result.get("themes", [])
    if themes:
        st.markdown("#### 🏷️ Key Themes")
        theme_cols = st.columns(min(len(themes), 5))
        for idx, theme in enumerate(themes[:5]):
            with theme_cols[idx % len(theme_cols)]:
                st.badge(theme)

    orig_min = reading_time_minutes(original_text)
    summary_text = " ".join(bullets) + " " + result.get("tldr", "")
    summary_sec = reading_time_seconds(summary_text)
    st.caption(
        f"⏱️ Original: ~{orig_min:.1f} min read → "
        f"Summary: ~{max(summary_sec, 1):.0f} sec read"
    )

    usage = result.get("usage", {})
    st.markdown("#### 🔢 Token Usage")
    tok_cols = st.columns(3)
    tok_cols[0].metric("Prompt tokens", usage.get("prompt_tokens", 0))
    tok_cols[1].metric("Completion tokens", usage.get("completion_tokens", 0))
    tok_cols[2].metric("Total tokens", usage.get("total_tokens", 0))

    st.divider()
    st.markdown("#### 📤 Export")

    plain_text = _format_summary_plain(result)
    md_text = _format_summary_markdown(result)

    exp_cols = st.columns(3)
    with exp_cols[0]:
        if st.button("📋 Copy Summary", use_container_width=True):
            st.session_state.show_copy_block = True
    with exp_cols[1]:
        st.download_button(
            label="💾 Download as .txt",
            data=plain_text,
            file_name="summary.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with exp_cols[2]:
        st.download_button(
            label="📄 Download as .md",
            data=md_text,
            file_name="summary.md",
            mime="text/markdown",
            use_container_width=True,
        )

    if st.session_state.show_copy_block:
        st.code(plain_text, language=None)


_init_session_state()

api_key = os.getenv("OPENAI_API_KEY", "").strip()

st.title("📝 AI Text Summariser")
st.caption(
    "Paste or upload any article or document and get an instant AI-powered summary."
)

if not api_key or api_key == "your_openai_api_key_here":
    st.warning(
        "⚠️ **OpenAI API key not configured.** "
        "Copy `.env.example` to `.env` and add your key:\n\n"
        "`OPENAI_API_KEY=sk-your-key-here`"
    )

with st.sidebar:
    st.header("⚙️ Controls")
    bullet_count = st.slider(
        "🔢 Bullet count",
        min_value=3,
        max_value=10,
        value=5,
        help="Number of bullet points in the summary.",
    )
    length = st.radio(
        "📏 Summary length",
        options=LENGTH_OPTIONS,
        index=1,
        horizontal=True,
    )
    language = st.selectbox(
        "🌐 Language",
        options=LANGUAGE_OPTIONS,
        index=0,
    )
    model = st.selectbox(
        "🤖 Model",
        options=MODEL_OPTIONS,
        index=0,
    )
    st.divider()
    if st.button("🗑️ Clear", use_container_width=True):
        _reset_inputs()
        st.rerun()

tab_summarise, tab_history = st.tabs(["✨ Summarise", "📜 History"])

with tab_summarise:
    col_input, col_output = st.columns([3, 1])

    with col_input:
        st.subheader("📥 Text Input")

        uploaded_file = st.file_uploader(
            "Upload a .txt or .pdf file",
            type=["txt", "pdf"],
            key=f"file_uploader_{st.session_state.file_upload_key}",
            help="Uploaded file text will auto-fill the input area.",
        )

        if uploaded_file is not None:
            try:
                if uploaded_file.name.lower().endswith(".pdf"):
                    extracted = extract_text_from_pdf(uploaded_file)
                else:
                    extracted = uploaded_file.read().decode("utf-8", errors="replace")
                st.session_state.input_text = clean_text(extracted)
            except Exception:
                st.error(
                    "Failed to extract text from the uploaded file. "
                    "Please try a different file or paste the text manually."
                )

        input_text = st.text_area(
            "Paste your article or document text here",
            height=320,
            placeholder="Paste at least 100 characters of text to summarise…",
            key="input_text",
        )

        char_count = len(input_text)
        wc = word_count(input_text)
        st.caption(f"📊 **{char_count:,}** characters · **{wc:,}** words")

        st.divider()

        summarise_clicked = st.button(
            "Summarise ✨",
            type="primary",
            use_container_width=True,
        )

    with col_output:
        st.subheader("📤 Results")

        if st.session_state.last_result is None:
            st.markdown(
                "_Your summary will appear here after you click "
                "**Summarise ✨**._"
            )
        else:
            _render_output(
                st.session_state.last_result,
                st.session_state.last_original_text,
            )

    if summarise_clicked:
        cleaned = clean_text(input_text)

        if not cleaned:
            st.warning("Please enter some text before summarising.")
        elif len(cleaned) < MIN_CHARS:
            st.warning("Please paste at least 100 characters.")
        elif not api_key or api_key == "your_openai_api_key_here":
            st.warning(
                "OpenAI API key is missing. Add OPENAI_API_KEY to your .env file."
            )
        else:
            api_text, was_truncated = truncate_for_api(cleaned)
            if was_truncated:
                st.warning(
                    f"Your text exceeded 15,000 characters and was truncated "
                    f"to fit the API limit."
                )

            with st.spinner("Summarising your text…"):
                result = summarise(
                    text=api_text,
                    bullet_count=bullet_count,
                    length=length,
                    language=language,
                    model=model,
                )

            if result is not None:
                st.session_state.last_result = result
                st.session_state.last_original_text = cleaned
                _add_to_history(
                    cleaned,
                    result,
                    {
                        "bullet_count": bullet_count,
                        "length": length,
                        "language": language,
                        "model": model,
                    },
                )
                st.rerun()

with tab_history:
    st.subheader("📜 Summary History")

    if not st.session_state.history:
        st.info("No summaries yet. Summarise some text to build your history.")
    else:
        for i, entry in enumerate(st.session_state.history):
            with st.expander(
                f"📄 {entry['title']} — {entry['timestamp']}",
                expanded=(i == 0),
            ):
                settings = entry.get("settings", {})
                st.caption(
                    f"Model: {settings.get('model', 'N/A')} · "
                    f"Length: {settings.get('length', 'N/A')} · "
                    f"Language: {settings.get('language', 'N/A')} · "
                    f"Bullets: {settings.get('bullet_count', 'N/A')}"
                )
                result = entry["result"]
                st.info(f"⚡ **TL;DR**\n\n{result.get('tldr', 'N/A')}")
                bullets = result.get("bullets", [])
                if bullets:
                    st.markdown(
                        "\n".join(
                            f"{j}. {b}"
                            for j, b in enumerate(bullets, start=1)
                        )
                    )
                themes = result.get("themes", [])
                if themes:
                    theme_cols = st.columns(min(len(themes), 5))
                    for idx, theme in enumerate(themes[:5]):
                        with theme_cols[idx % len(theme_cols)]:
                            st.badge(theme)

        st.divider()
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()
