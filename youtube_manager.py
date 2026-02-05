# youtube_manager.py
import os
import pickle
import datetime
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import config

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


class YouTubeManager:
    def __init__(self):
        self.credentials = self.authenticate()
        self.youtube = build("youtube", "v3", credentials=self.credentials)

    def authenticate(self):
        creds = None
        if os.path.exists(config.TOKEN_PICKLE_FILE):
            with open(config.TOKEN_PICKLE_FILE, "rb") as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    config.CLIENT_SECRETS_FILE, SCOPES
                )
                creds = flow.run_local_server(port=0)
            with open(config.TOKEN_PICKLE_FILE, "wb") as token:
                pickle.dump(creds, token)
        return creds

    def get_top_trend(self, region_code="TR"):
        print("📊 Trendler kontrol ediliyor...")
        request = self.youtube.videos().list(
            part="snippet", chart="mostPopular", regionCode=region_code, maxResults=5
        )
        response = request.execute()
        # İlk geçerli başlığı al
        for item in response["items"]:
            title = item["snippet"]["title"]
            print(f"   Bulunan Trend: {title}")
            return title  # En popüler olanı döndür
        return "Technology News"  # Fallback

    def upload_video(self, file_path, title, description, tags):

        print(f"🚀 Yükleme Başlıyor: {title}")
        print(f"🏷️ Etiketler: {tags}")

        body = {
            "snippet": {
                "title": title[:100],  # YouTube sınırı 100 karakter
                "description": description,
                "tags": tags,  # Artık dinamik listeyi buraya veriyoruz
                "categoryId": "28",  # Science & Technology (İstersen değiştirebilirsin)
            },
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
        }

        media = MediaFileUpload(file_path, chunksize=-1, resumable=True)

        request = self.youtube.videos().insert(
            part="snippet,status", body=body, media_body=media
        )

        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"   Yükleniyor: %{int(status.progress() * 100)}")

        print("✅ Yükleme Tamamlandı!")
        return response
