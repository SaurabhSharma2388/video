"""Use Claude to pick the best story of the day and write a Hinglish Shorts script.

Output is a structured dict:
{
  "chosen_title": str,
  "chosen_link": str,
  "video_title": str,          # YouTube title (<=100 chars, includes #Shorts)
  "description": str,          # YouTube description
  "hashtags": [str, ...],
  "scenes": [
      {"narration": str, "image_prompt": str},
      ...
  ]
}
"""
from __future__ import annotations

import json

import anthropic

import config

SYSTEM = """You are the writer for a fast, punchy Hindi-English (Hinglish) YouTube \
Shorts channel about AI news called "Sharma ji ka Gyan & Tricks". Your audience is \
young Indian tech enthusiasts. You write in Roman-script Hinglish (Hindi words spelled \
in English letters, mixed naturally with English tech terms) — the way people actually \
talk, e.g. "Aaj ki sabse badi AI news yeh hai ki OpenAI ne ..." You are energetic but \
never cringe, and you never invent facts."""

PROMPT_TEMPLATE = """Here are today's recent AI news headlines with summaries:

{news_block}

TASK
1. Pick the SINGLE most interesting / shareable story for a general tech audience.
2. Write a YouTube Shorts narration script in Roman-script Hinglish.
   - Total spoken length must be UNDER 55 seconds → about 130-150 words TOTAL across all scenes.
   - Structure: HOOK → 2-3 KEY FACTS → WHY IT MATTERS → CALL-TO-ACTION.
   - The call-to-action should ask viewers to like and follow "Sharma ji ka Gyan & Tricks" for daily AI news.
   - Only use facts present in the provided summaries. Do not fabricate numbers or quotes.
3. Break the script into 4-6 SCENES. Each scene has:
   - "narration": one short spoken line of Hinglish (Roman script), 1-2 sentences.
   - "image_prompt": a vivid ENGLISH image-generation prompt describing a vertical
     visual for that line. No text/words in the image. Keep it concrete and cinematic.
4. Write YouTube metadata:
   - "video_title": catchy, <= 90 characters, MUST end with " #Shorts".
   - "description": 2-3 sentences summarizing the story + a line crediting the source, then a few relevant hashtags.
   - "hashtags": array of 6-10 relevant hashtags (each starting with #), including #AI and #Shorts.

Return ONLY a JSON object with these exact keys and nothing else (no markdown, no backticks):
{{
  "chosen_title": "...",
  "chosen_link": "...",
  "video_title": "... #Shorts",
  "description": "...",
  "hashtags": ["#...", "..."],
  "scenes": [
    {{"narration": "...", "image_prompt": "..."}}
  ]
}}"""


def _news_block(items: list[dict]) -> str:
    lines = []
    for i, it in enumerate(items, 1):
        lines.append(
            f"{i}. TITLE: {it['title']}\n"
            f"   SOURCE: {it['source']}\n"
            f"   LINK: {it['link']}\n"
            f"   SUMMARY: {it['summary']}"
        )
    return "\n\n".join(lines)


def _extract_json(text: str) -> dict:
    """Parse a JSON object out of the model response, tolerating stray text/backticks."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.lstrip().startswith("json"):
            text = text.lstrip()[4:]
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON object found in model response:\n{text[:500]}")
    return json.loads(text[start : end + 1])


def generate_script(items: list[dict]) -> dict:
    if not items:
        raise RuntimeError("No news items to work with.")
    if not config.ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not set.")

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    prompt = PROMPT_TEMPLATE.format(news_block=_news_block(items))

    msg = client.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=2000,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    data = _extract_json(raw)

    # ---- validation / light normalisation -------------------------------
    scenes = data.get("scenes") or []
    if not scenes:
        raise ValueError("Model returned no scenes.")
    for s in scenes:
        s["narration"] = (s.get("narration") or "").strip()
        s["image_prompt"] = (s.get("image_prompt") or "").strip()
    data["scenes"] = [s for s in scenes if s["narration"] and s["image_prompt"]]

    title = (data.get("video_title") or "AI News Today").strip()
    if "#shorts" not in title.lower():
        title = f"{title} #Shorts"
    data["video_title"] = title[:100]

    tags = data.get("hashtags") or []
    for must in ("#AI", "#Shorts"):
        if not any(t.lower() == must.lower() for t in tags):
            tags.append(must)
    data["hashtags"] = tags

    word_count = sum(len(s["narration"].split()) for s in data["scenes"])
    print(f"  chosen: {data.get('chosen_title')!r}")
    print(f"  {len(data['scenes'])} scenes, ~{word_count} words")
    return data


if __name__ == "__main__":
    from src.news import fetch_recent_news

    print(json.dumps(generate_script(fetch_recent_news()), indent=2, ensure_ascii=False))
