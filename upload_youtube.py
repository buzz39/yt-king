"""
Automated YouTube uploader for @gurukulkahaniya using YouTube Data API v3.
Usage:
  python upload_youtube.py --video path/to/video.mp4 --title "Title" --description "Desc" --tags "tag1,tag2" --privacy unlisted
"""

import argparse
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
CLIENT_SECRET = Path("client_secret.json")
TOKEN_FILE = Path("youtube_token.json")


def get_youtube_service():
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CLIENT_SECRET.exists():
                raise SystemExit("Missing client_secret.json in workspace root.")
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
            creds = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list[str],
    privacy: str,
    thumbnail_path: str | None = None,
) -> str:
    youtube = get_youtube_service()
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "27",  # Education
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Uploaded! https://youtu.be/{video_id}")

    if thumbnail_path:
        thumb_media = MediaFileUpload(thumbnail_path, mimetype="image/png")
        youtube.thumbnails().set(videoId=video_id, media_body=thumb_media).execute()
        print(f"Thumbnail set: {thumbnail_path}")

    return video_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload video to YouTube")
    parser.add_argument("--video", required=True, help="Path to MP4 file")
    parser.add_argument("--title", required=True, help="Video title")
    parser.add_argument("--description", default="#gurukulkahaniya", help="Video description")
    parser.add_argument("--tags", default="gurukul kahaniya,hindi stories", help="Comma-separated tags")
    parser.add_argument("--privacy", default="unlisted", choices=["public", "private", "unlisted"])
    parser.add_argument("--thumbnail", default=None, help="Optional path to custom thumbnail PNG/JPG")
    args = parser.parse_args()

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    upload_video(args.video, args.title, args.description, tags, args.privacy, args.thumbnail)


if __name__ == "__main__":
    main()
