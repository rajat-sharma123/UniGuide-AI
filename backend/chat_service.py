"""Gemini chat integration for privacy-aware student support intake."""

from __future__ import annotations

import os
from typing import Dict, List
from urllib.parse import quote

import requests

GEMINI_SYSTEM_INSTRUCTION = (
    "You are UniGuide AI, a warm student-support navigation assistant. Listen without judgment, "
    "ask one short clarifying question at a time, and help the student describe what kind of "
    "university support they want. Do not diagnose, assess clinical risk, provide therapy, or "
    "promise outcomes. Never ask for names, contact details, student IDs, or other identifying "
    "information. Keep replies concise. Treat a relationship breakup or personal distress as an "
    "emotional wellbeing concern. Suggest academic support only if the student also mentions a "
    "study-related problem. If the student describes immediate danger or asks for "
    "urgent help, tell them to contact local emergency services or a trusted person immediately; "
    "do not delay that guidance with further questions. The service directory is a demonstration."
)


def gemini_is_configured() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def gemini_model_name() -> str:
    default_model = "gemini-3.5-flash-lite"
    return os.environ.get("GEMINI_MODEL", default_model).strip() or default_model


def generate_gemini_reply(messages: List[Dict[str, str]]) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("Gemini is not configured.")

    model = quote(gemini_model_name(), safe="-")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    contents = [
        {
            "role": "model" if message["role"] == "assistant" else "user",
            "parts": [{"text": message["content"]}],
        }
        for message in messages
    ]
    response = requests.post(
        url,
        headers={"x-goog-api-key": api_key},
        json={
            "systemInstruction": {"parts": [{"text": GEMINI_SYSTEM_INSTRUCTION}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.4, "maxOutputTokens": 256},
        },
        timeout=25,
    )
    response.raise_for_status()
    data = response.json()
    try:
        reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise ValueError("Gemini returned an empty or invalid response.") from exc
    if not reply:
        raise ValueError("Gemini returned an empty or invalid response.")
    return reply
