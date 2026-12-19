"""
generator.py - Talks to the OpenRouter API and validates inputs.

OpenRouter exposes an OpenAI-compatible chat API, so one HTTP call works for many models.
"""
import os

import requests

from prompts import SYSTEM_PROMPT, TEMPLATES, TONES, build_prompt, build_refine_prompt

API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openrouter/free"   # routes to whichever free model is available
TIMEOUT_SECONDS = 60
MAX_TOPIC_CHARS = 2000


class GenerationError(Exception):
    """Raised with a user-friendly message when generation fails."""


def get_api_key(user_value: str = "") -> str:
    """Key from the app box first, then the OPENROUTER_API_KEY environment variable."""
    return (user_value or os.environ.get("OPENROUTER_API_KEY", "")).strip()


def count_stats(text: str) -> dict:
    """Word, character and character-without-spaces counts."""
    return {"words": len(text.split()), "chars": len(text),
            "chars_no_spaces": len("".join(text.split()))}


def validate(content_type: str, topic: str, tone: str, api_key: str):
    if not api_key:
        raise GenerationError("No API key found. Paste your OpenRouter key in the sidebar "
                              "or set the OPENROUTER_API_KEY environment variable.")
    if content_type not in TEMPLATES:
        raise GenerationError("Please choose a valid content type.")
    if tone not in TONES:
        raise GenerationError("Please choose a valid tone.")
    if not topic.strip():
        raise GenerationError("Please enter a topic first.")
    if len(topic) > MAX_TOPIC_CHARS:
        raise GenerationError(f"The topic is too long (max {MAX_TOPIC_CHARS} characters).")


def call_api(user_prompt: str, api_key: str, model: str = DEFAULT_MODEL,
             temperature: float = 0.7) -> str:
    """Send one chat request and return the text, or raise GenerationError."""
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {
        "model": model or DEFAULT_MODEL,
        "temperature": temperature,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": user_prompt}],
    }
    try:
        resp = requests.post(API_URL, headers=headers, json=body, timeout=TIMEOUT_SECONDS)
    except requests.exceptions.Timeout:
        raise GenerationError("The request timed out. Please try again.")
    except requests.exceptions.ConnectionError:
        raise GenerationError("Could not connect. Check your internet connection.")
    except requests.exceptions.RequestException as e:
        raise GenerationError(f"Network error: {e}")

    if resp.status_code != 200:
        raise GenerationError(_http_message(resp))
    try:
        text = resp.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise GenerationError("The API returned an unexpected response. Please try again.")
    if not text or not text.strip():
        raise GenerationError("The model returned an empty answer. Please click Regenerate.")
    return text.strip()


def _http_message(resp) -> str:
    code = resp.status_code
    if code == 401:
        return "Invalid API key (401). Check that you copied the full OpenRouter key."
    if code == 402:
        return "Not enough credits (402). Use the free model 'openrouter/free' or add credits."
    if code == 429:
        return "Rate limit reached (429). Wait a minute and try again."
    if code >= 500:
        return f"The AI service is having problems ({code}). Please try again shortly."
    try:
        detail = resp.json().get("error", {}).get("message", "")
    except ValueError:
        detail = ""
    return f"Request failed ({code}). {detail}".strip()


def generate(content_type, topic, tone, api_key, model=DEFAULT_MODEL, words=0, temperature=0.7):
    validate(content_type, topic, tone, api_key)
    return call_api(build_prompt(content_type, topic, tone, words), api_key, model, temperature)


def refine(previous, instruction, api_key, model=DEFAULT_MODEL):
    if not api_key:
        raise GenerationError("No API key found.")
    if not instruction.strip():
        raise GenerationError("Please type how you want the content changed.")
    return call_api(build_refine_prompt(previous, instruction), api_key, model, 0.7)
