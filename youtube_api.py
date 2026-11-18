import os
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]

def connect_youtube():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("client_secret.json"):
                raise FileNotFoundError("Fichier client_secret.json introuvable")

            flow = InstalledAppFlow.from_client_secrets_file(
                "client_secret.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def get_my_videos(max_videos=50):
    youtube = connect_youtube()

    channel_response = youtube.channels().list(
        part="snippet,contentDetails,statistics",
        mine=True
    ).execute()

    channels = channel_response.get("items", [])
    if not channels:
        return []

    channel = channels[0]
    uploads_playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]

    playlist_response = youtube.playlistItems().list(
        part="contentDetails",
        playlistId=uploads_playlist,
        maxResults=min(max_videos, 50)
    ).execute()

    video_ids = [
        item["contentDetails"]["videoId"]
        for item in playlist_response.get("items", [])
    ]

    if not video_ids:
        return []

    videos_response = youtube.videos().list(
        part="snippet,statistics",
        id=",".join(video_ids)
    ).execute()

    results = []

    for video in videos_response.get("items", []):
        stats = video.get("statistics", {})
        snippet = video.get("snippet", {})

        results.append({
            "id": video["id"],
            "titre": snippet.get("title", "Sans titre"),
            "date": snippet.get("publishedAt", ""),
            "vues": int(stats.get("viewCount", 0)),
            "likes": int(stats.get("likeCount", 0)),
            "commentaires": int(stats.get("commentCount", 0)),
            "url": "https://www.youtube.com/watch?v=" + video["id"]
        })

    return results


if __name__ == "__main__":
    try:
        videos = get_my_videos()

        print("\n--- MES VIDEOS YOUTUBE ---\n")

        if not videos:
            print("Aucune vidéo trouvée sur cette chaîne.")

        for video in videos:
            print("Titre :", video["titre"])
            print("Date :", video["date"])
            print("Vues :", video["vues"])
            print("Likes :", video["likes"])
            print("Commentaires :", video["commentaires"])
            print("Lien :", video["url"])
            print("-" * 45)

    except Exception as error:
        print("\nErreur :", error)
