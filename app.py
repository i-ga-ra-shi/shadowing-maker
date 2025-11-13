"""Streamlit app for generating level-specific English shadowing content."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Dict, List

import streamlit as st
from openai import OpenAI


@dataclass
class PromptSettings:
    level_description: str
    word_goal: str
    genre: str
    mode: str
    topic: str


TEXT_LENGTH_HINTS: Dict[str, str] = {
    "少なめ": "80-120 words",
    "普通": "130-170 words",
    "多め": "180-230 words",
}

GENRE_OPTIONS = ["会話", "物語", "ビジネス", "ニュース", "ライフスタイル"]
MODE_OPTIONS = ["ナレーション", "会話形式", "レクチャー", "メール/ドキュメント"]
VOICE_OPTIONS = ["alloy", "verse", "aria", "sage"]


def build_prompt(settings: PromptSettings) -> str:
    """Create the instruction string for the OpenAI model."""
    topic_line = f"Topic focus: {settings.topic}." if settings.topic else ""
    return f"""
You are an expert English tutor who writes engaging passages for shadowing.
Craft one passage that follows these requirements:
- Target proficiency: {settings.level_description}
- Desired length: {settings.word_goal}
- Genre: {settings.genre}
- Presentation: {settings.mode}
{topic_line}

Return a valid JSON object with the keys:
  "title": concise title,
  "english_text": final passage ready for learners,
  "japanese_summary": short summary in Japanese,
  "shadowing_tip": single actionable tip in Japanese,
  "vocabulary": array of 3-5 items. Each item must include
        "term", "meaning_ja", and "pronunciation".
Do not include any additional text outside of the JSON.
""".strip()


def parse_model_response(raw: str) -> Dict:
    """Extract JSON payload from the model output."""
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("モデルからJSON形式の応答を取得できませんでした。")
    cleaned = raw[start : end + 1]
    return json.loads(cleaned)


def ensure_client(api_key: str | None) -> OpenAI | None:
    """Instantiate the OpenAI client only when a key exists."""
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_content(client: OpenAI, prompt: str) -> Dict:
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.6,
        messages=[
            {
                "role": "system",
                "content": "You write JSON responses for an educational app.",
            },
            {"role": "user", "content": prompt},
        ],
    )
    raw_text = completion.choices[0].message.content
    return parse_model_response(raw_text)


def synthesize_audio(client: OpenAI, english_text: str, voice: str) -> bytes:
    response = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        voice=voice,
        input=english_text,
    )
    return b"".join(chunk for chunk in response.iter_bytes())


def render_vocabulary_table(items: List[Dict]) -> None:
    if not items:
        return
    st.markdown("### キー語彙")
    st.table(items)


def main() -> None:
    st.set_page_config(page_title="Shadowing Maker", page_icon="🗣️", layout="wide")
    st.title("Shadowing Maker 🗣️")
    st.write("レベル別の英文と音声で、いつでもシャドウイング練習！")

    default_key = os.getenv("OPENAI_API_KEY", "")
    api_key = st.text_input("OpenAI API Key", value=default_key, type="password")
    client = ensure_client(api_key)

    st.sidebar.header("コンテンツ条件")
    level_mode = st.sidebar.selectbox("レベル指定", ["英検", "TOEIC", "自由入力"])
    if level_mode == "英検":
        grade = st.sidebar.selectbox("英検の級", [
            "5級",
            "4級",
            "3級",
            "準2級",
            "2級",
            "準1級",
            "1級",
        ])
        level_description = f"EIKEN {grade} level"
    elif level_mode == "TOEIC":
        score = st.sidebar.slider("目標スコア", min_value=400, max_value=990, step=10, value=800)
        level_description = f"TOEIC {score} score equivalent"
    else:
        custom = st.sidebar.text_input("レベルを自由に記述", "University student with TOEFL80")
        level_description = custom or "Intermediate learner"

    length_choice = st.sidebar.radio("文字量", list(TEXT_LENGTH_HINTS.keys()), index=1)
    word_goal = TEXT_LENGTH_HINTS[length_choice]
    genre = st.sidebar.selectbox("ジャンル", GENRE_OPTIONS)
    mode = st.sidebar.selectbox("文体/形式", MODE_OPTIONS)
    topic = st.sidebar.text_input("トピックのキーワード (任意)")
    voice = st.sidebar.selectbox("音声の声質", VOICE_OPTIONS, index=0)

    with st.form("generator"):
        st.subheader("プレビュー条件")
        st.write(
            f"**レベル:** {level_description}  |  **長さ:** {word_goal}  |  "
            f"**ジャンル:** {genre}  |  **形式:** {mode}"
        )
        st.write("必要に応じてトピックを調整してから生成してください。")
        submitted = st.form_submit_button("英文と音声を生成", use_container_width=True)

    if submitted:
        if not client:
            st.error("OpenAI API Key を入力してください。")
            return

        settings = PromptSettings(
            level_description=level_description,
            word_goal=word_goal,
            genre=genre,
            mode=mode,
            topic=topic,
        )
        prompt = build_prompt(settings)

        with st.spinner("英文を作成中..."):
            try:
                content = generate_content(client, prompt)
            except Exception as exc:  # pylint: disable=broad-except
                st.error(f"文章の生成に失敗しました: {exc}")
                return

        st.success("英文を生成しました！")
        st.markdown(f"## {content.get('title', '生成結果')}")
        st.markdown("### English Text")
        st.write(content.get("english_text", ""))
        st.markdown("### 日本語サマリー")
        st.write(content.get("japanese_summary", ""))
        st.markdown("### シャドウイングのコツ")
        st.write(content.get("shadowing_tip", ""))
        render_vocabulary_table(content.get("vocabulary", []))

        with st.spinner("音声を合成中..."):
            try:
                audio_bytes = synthesize_audio(client, content.get("english_text", ""), voice)
            except Exception as exc:  # pylint: disable=broad-except
                st.warning(f"音声の生成に失敗しました: {exc}")
                return

        st.audio(audio_bytes, format="audio/mp3")
        st.download_button(
            "音声をダウンロード", data=audio_bytes, file_name="shadowing_practice.mp3", mime="audio/mpeg"
        )


if __name__ == "__main__":
    main()
