# google_access_token.py
# 用 code 向 Google 換 access_token

import requests
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")


def get_access_token(code):

    token_res = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "redirect_uri": "http://127.0.0.1:3000/google/callback",
            "grant_type": "authorization_code",
        },
    )

    token_json = token_res.json()

    return token_json["access_token"]