"""OpenAI API logic for text summarisation."""

import json
import os

import streamlit as st
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APITimeoutError,
    AuthenticationError,
    OpenAI,
    RateLimitError,
)

load_dotenv()

LENGTH_INSTRUCTIONS = {
    "Short": (
        "Keep the summary concise. TL;DR should be one short sentence. "
        "Each bullet should be brief (under 20 words)."
    ),
    "Medium": (
        "Provide a balanced summary. TL;DR should be one clear sentence. "
        "Each bullet should capture a key point in moderate detail."
    ),
    "Detailed": (
        "Provide a thorough summary. TL;DR should be a comprehensive sentence. "
        "Each bullet should include supporting detail and context."
    ),
}


def _build_system_prompt(
    bullet_count: int, length: str, language: str
) -> str:
    """Build the system prompt for the summarisation request."""
    length_detail = LENGTH_INSTRUCTIONS.get(length, LENGTH_INSTRUCTIONS["Medium"])
    return f"""You are an expert text summariser. Analyse the user's text and return a JSON object with exactly these keys:

- "tldr": A single bold-worthy sentence capturing the essence of the text (plain text, no markdown).
- "bullets": An array of exactly {bullet_count} strings. Each string is one bullet-point summary item. Number them logically by importance.
- "themes": An array of 3 to 5 short keyword strings (1-3 words each) representing key themes or topics.

Requirements:
- Write ALL content in {language}.
- {length_detail}
- The "bullets" array MUST contain exactly {bullet_count} items.
- The "themes" array MUST contain between 3 and 5 items.
- Return ONLY valid JSON with no markdown fences or extra text."""


def summarise(
    text: str,
    bullet_count: int,
    length: str,
    language: str,
    model: str,
) -> dict | None:
    """
    Summarise text using the OpenAI API.

    Returns:
        Dict with keys: tldr, bullets, themes, usage (token counts).
        None if an error occurred (errors are shown via st.error).
    """
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        st.error("OpenAI API key is not configured.")
        return None

    client = OpenAI(api_key=api_key)
    system_prompt = _build_system_prompt(bullet_count, length, language)

    try:
        response = client.chat.completions.create(
            model=model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Summarise the following text:\n\n{text}",
                },
            ],
            timeout=60,
        )
    except AuthenticationError:
        st.error(
            "Authentication failed. Please check that your OPENAI_API_KEY "
            "in the .env file is valid."
        )
        return None
    except RateLimitError:
        st.error(
            "Rate limit exceeded. Please wait a moment and try again, "
            "or check your OpenAI account usage limits."
        )
        return None
    except APIConnectionError:
        st.error(
            "Could not connect to the OpenAI API. Please check your "
            "internet connection and try again."
        )
        return None
    except APITimeoutError:
        st.error(
            "The request timed out. Please try again with a shorter text "
            "or check your connection."
        )
        return None
    except Exception as exc:
        st.error(f"An unexpected error occurred: {exc}. Please try again.")
        return None

    raw_content = response.choices[0].message.content or ""
    usage = response.usage

    try:
        parsed = json.loads(raw_content)
    except json.JSONDecodeError:
        return {
            "tldr": raw_content[:200] if raw_content else "Summary unavailable.",
            "bullets": [raw_content] if raw_content else [],
            "themes": [],
            "usage": {
                "prompt_tokens": usage.prompt_tokens if usage else 0,
                "completion_tokens": usage.completion_tokens if usage else 0,
                "total_tokens": usage.total_tokens if usage else 0,
            },
            "parse_failed": True,
        }

    return {
        "tldr": parsed.get("tldr", ""),
        "bullets": parsed.get("bullets", []),
        "themes": parsed.get("themes", []),
        "usage": {
            "prompt_tokens": usage.prompt_tokens if usage else 0,
            "completion_tokens": usage.completion_tokens if usage else 0,
            "total_tokens": usage.total_tokens if usage else 0,
        },
        "parse_failed": False,
    }
