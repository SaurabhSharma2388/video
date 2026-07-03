"""One-time local helper: get a YouTube refresh token for headless uploads.

USAGE
  1. In Google Cloud Console, create an OAuth 2.0 Client ID of type "Desktop app"
     for a project with the "YouTube Data API v3" enabled.
  2. Download the client secret JSON, or just note the client_id / client_secret.
  3. Run:  python tools/get_youtube_token.py
     (either pass --client-secrets path/to/client_secret.json, or set
      YT_CLIENT_ID and YT_CLIENT_SECRET env vars).
  4. A browser window opens; log in with the channel's Google account and approve.
  5. The script prints YT_REFRESH_TOKEN — store it (plus client id/secret) as GitHub
     Actions secrets.

Requires: pip install google-auth-oauthlib
"""
import argparse
import json
import os
import tempfile

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--client-secrets", help="Path to client_secret.json (optional)")
    args = ap.parse_args()

    if args.client_secrets:
        secrets_path = args.client_secrets
        cleanup = False
    else:
        cid = os.environ.get("YT_CLIENT_ID")
        csec = os.environ.get("YT_CLIENT_SECRET")
        if not (cid and csec):
            raise SystemExit(
                "Provide --client-secrets, or set YT_CLIENT_ID and YT_CLIENT_SECRET."
            )
        data = {
            "installed": {
                "client_id": cid,
                "client_secret": csec,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        }
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(data, tmp)
        tmp.close()
        secrets_path = tmp.name
        cleanup = True

    flow = InstalledAppFlow.from_client_secrets_file(secrets_path, SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")

    if cleanup:
        os.unlink(secrets_path)

    print("\n=== Store these as secrets ===")
    print("YT_CLIENT_ID     =", creds.client_id)
    print("YT_CLIENT_SECRET =", creds.client_secret)
    print("YT_REFRESH_TOKEN =", creds.refresh_token)


if __name__ == "__main__":
    main()
