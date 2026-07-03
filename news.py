"""Pull the latest AI news from free RSS feeds and filter to recent items."""
from __future__ import annotations

import time
from datetime import datetime, timezone, timedelta

import feedparser

import config


def _entry_datetime(entry) -> datetime | None:
    """Best-effort published/updated time as an aware UTC datetime."""
    for key in ("published_parsed", "updated_parsed"):
        t = entry.get(key)
        if t:
            return datetime.fromtimestamp(time.mktime(t), tz=timezone.utc)
    return None


def _clean(text: str) -> str:
    """Strip HTML tags and collapse whitespace from RSS summaries."""
    import re
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = re.sub(r"&[a-z]+;", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_recent_news() -> list[dict]:
    """Return recent AI news items across all configured feeds, newest first.

    Each item: {title, summary, link, source, published (iso str)}.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=config.NEWS_WINDOW_HOURS)
    seen_titles: set[str] = set()
    items: list[dict] = []

    for feed_url in config.RSS_FEEDS:
        try:
            parsed = feedparser.parse(feed_url)
        except Exception as e:  # a single bad feed shouldn't kill the run
            print(f"  ! failed to parse {feed_url}: {e}")
            continue

        source = parsed.feed.get("title", feed_url)
        for entry in parsed.entries:
            dt = _entry_datetime(entry)
            if dt is None or dt < cutoff:
                continue

            title = (entry.get("title") or "").strip()
            key = title.lower()
            if not title or key in seen_titles:
                continue
            seen_titles.add(key)

            items.append(
                {
                    "title": title,
                    "summary": _clean(entry.get("summary", ""))[:600],
                    "link": entry.get("link", ""),
                    "source": source,
                    "published": dt.isoformat(),
                    "_dt": dt,
                }
            )

    items.sort(key=lambda x: x["_dt"], reverse=True)
    items = items[: config.MAX_CANDIDATES]
    for it in items:
        it.pop("_dt", None)

    print(f"  found {len(items)} recent items across {len(config.RSS_FEEDS)} feeds")
    return items


if __name__ == "__main__":
    for i, it in enumerate(fetch_recent_news(), 1):
        print(f"{i:2}. [{it['source']}] {it['title']}")
