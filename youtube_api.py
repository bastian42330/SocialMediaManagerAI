import secrets
import hmac
import hashlib
import os
import streamlit as st

from google_auth_oauthlib.flow import InstalledAppFlow, Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]


# ---------- CONNEXION SUR PC ----------

def connect_youtube_local():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json", SCOPES
        )

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        if not os.path.exists("client_secret.json"):
            raise FileNotFoundError(
                "Fichier client_secret.json introuvable"
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json", SCOPES
        )
        creds = flow.run_local_server(port=0)

    with open("token.json", "w", encoding="utf-8") as token:
        token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)


# ---------- CONNEXION SUR STREAMLIT ----------

def create_web_flow(state=None):
    config = {
        "web": {
            "client_id": st.secrets["google_oauth"]["client_id"],
            "client_secret": st.secrets["google_oauth"]["client_secret"],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [
                st.secrets["google_oauth"]["redirect_uri"]
            ]
        }
    }

    flow = Flow.from_client_config(
        config,
        scopes=SCOPES,
        state=state
    )

    flow.redirect_uri = st.secrets["google_oauth"]["redirect_uri"]
    return flow


d
def get_youtube_auth_url():
    # Génère un état signé qui reste vérifiable après le retour de Google
    secret = st.secrets["google_oauth"]["client_secret"]
    nonce = secrets.token_urlsafe(24)

    signature = hmac.new(
        secret.encode("utf-8"),
        nonce.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    state = nonce + "." + signature

    flow = create_web_flow(state=state)

    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )

    return auth_url


def complete_youtube_auth(code, state):
    if not state or "." not in state:
        raise ValueError("État OAuth manquant ou invalide.")

    nonce, received_signature = state.rsplit(".", 1)

    secret = st.secrets["google_oauth"]["client_secret"]

    expected_signature = hmac.new(
        secret.encode("utf-8"),
        nonce.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        received_signature,
        expected_signature
    ):
        raise ValueError("Vérification de sécurité OAuth échouée.")

    flow = create_web_flow(state=state)
    flow.fetch_token(code=code)

    st.session_state.youtube_credentials = flow.credentials.to_json()

def complete_youtube_auth(code, state):
    expected_state = st.session_state.get("youtube_oauth_state")

    if not expected_state or state != expected_state:
        raise ValueError("État OAuth invalide. Recommence la connexion.")

    flow = create_web_flow(state=state)
    flow.fetch_token(code=code)

    st.session_state.youtube_credentials = (
        flow.credentials.to_json()
    )

    del st.session_state.youtube_oauth_state


def connect_youtube_web():
    credentials_json = st.session_state.get(
        "youtube_credentials"
    )

    if not credentials_json:
        raise ValueError("Compte YouTube non connecté.")

    creds = Credentials.from_authorized_user_info(
        __import__("json").loads(credentials_json),
        SCOPES
    )

    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        st.session_state.youtube_credentials = creds.to_json()

    if not creds.valid:
        raise ValueError("Connexion YouTube expirée. Reconnecte ton compte.")

    return build("youtube", "v3", credentials=creds)


# ---------- CHOIX DU MODE ----------

def connect_youtube():
    if os.path.exists("client_secret.json"):
        return connect_youtube_local()

    return connect_youtube_web()


# ---------- RECUPERATION DES VIDEOS ----------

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

    uploads_playlist = (
        channel["contentDetails"]["relatedPlaylists"]["uploads"]
    )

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
