"""Utility script to manually verify the OpenAI client configuration."""
from __future__ import annotations

import os

from openai import OpenAI


def main() -> None:
    """Generate a sample TOEIC reading exercise using the configured API key."""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY must be set before running openai_test.py")

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "user",
                "content": "TOEICのリーディング練習問題を200単語程度で作成してください",
            }
        ],
    )
    print(response.choices[0].message.content)


if __name__ == "__main__":
    main()
