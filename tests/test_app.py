"""Unit tests for prompt construction and parsing helpers."""
from __future__ import annotations

import json

import pytest

from app import PromptSettings, build_prompt, parse_model_response


@pytest.fixture()
def sample_settings() -> PromptSettings:
    """Provide a reusable settings object for prompt generation."""
    return PromptSettings(
        level_description="Advanced learner",
        word_goal="130-170 words",
        genre="ニュース",
        mode="ナレーション",
        topic="climate change",
    )


def test_build_prompt_includes_all_settings(sample_settings: PromptSettings) -> None:
    """The generated prompt should embed every selected option."""
    prompt = build_prompt(sample_settings)

    assert "Target proficiency: Advanced learner" in prompt
    assert "Desired length: 130-170 words" in prompt
    assert "Genre: ニュース" in prompt
    assert "Presentation: ナレーション" in prompt
    assert "Topic focus: climate change." in prompt


def test_parse_model_response_extracts_json_payload() -> None:
    """The parser should isolate the JSON object even with extra text around it."""
    payload = {
        "title": "Climate Alert",
        "english_text": "Stay aware of rising sea levels.",
        "japanese_summary": "海面上昇への注意喚起。",
        "shadowing_tip": "リズムに集中して音読しましょう。",
        "vocabulary": [
            {"term": "sea level", "meaning_ja": "海面", "pronunciation": "siː ˈlɛvəl"}
        ],
    }
    raw_response = f"Here you go!\n```json\n{json.dumps(payload)}\n```\nHappy practicing!"

    assert parse_model_response(raw_response) == payload


def test_parse_model_response_raises_for_missing_json() -> None:
    """A ValueError should be raised when the payload lacks JSON content."""
    with pytest.raises(ValueError):
        parse_model_response("No JSON here!")
