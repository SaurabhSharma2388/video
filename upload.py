"""Upload the finished Short to YouTube using a stored OAuth refresh token.

Run tools/get_youtube_token.py once locally to obtain YT_REFRESH_TOKEN, then store
YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN as environment variables / secrets.
"""
from __future__ import annotations

from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

import config

TOKEN_URI = "https://oauth2.googleapis.com/token"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _credentials() -> Credentials:
    missing = [k for k, v in {
        "YT_CLIENT_ID": config.YT_CLIENT_ID,
        "YT_CLIENT_SECRET": config.YT_CLIENT_SECRET,
        "YT_REFRESH_TOKEN": config.YT_REFRESH_TOKEN,
    }.items() if not v]
    if missing:
        raise RuntimeError(f"Missing YouTube credentials: {', '.join(missing)}")
    return Credentials(
        token=None,
        refresh_token=config.YT_REFRESH_TOKEN,
        client_id=config.YT_CLIENT_ID,
        client_secret=config.YT_CLIENT_SECRET,
        token_uri=TOKEN_URI,
        scopes=SCOPES,
    )


def upload_video(video_path: Path, meta: dict) -> str:
    """Upload and return the resulting video URL."""
    youtube = build("youtube", "v3", credentials=_credentials())

    tags = [t.lstrip("#") for t in meta.get("hashtags", [])]
    description = meta.get("description", "")
    if meta.get("hashtags"):
        description = description.rstrip() + "\n\n" + " ".join(meta["hashtags"])

    body = {
        "snippet": {
            "title": meta["video_title"][:100],
            "description": description[:4900],
            "tags": tags[:30],
            "categoryId": config.YT_CATEGORY_ID,
        },
        "status": {
            "privacyStatus": config.YT_PRIVACY,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True,
                            mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    print("  uploading to YouTube...")
    response = None
    while response is None:
        _, response = request.next_chunk()
    video_id = response["id"]
    url = f"https://youtu.be/{video_id}"
    print(f"  uploaded: {url}")
    return url
