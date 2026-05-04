"""Acceso a Strava API"""

import json
import requests
from datetime import datetime, timedelta
from pathlib import Path

_CONFIG_PATH = Path(__file__).parent / "config.json"

def _load_config():
    return json.loads(_CONFIG_PATH.read_text())

def get_access_token():
    cfg = _load_config()["strava"]
    r = requests.post(
        "https://www.strava.com/oauth/token",
        data={
            "client_id": cfg["client_id"],
            "client_secret": cfg["client_secret"],
            "refresh_token": cfg["refresh_token"],
            "grant_type": "refresh_token",
        },
        timeout=10,
    )
    r.raise_for_status()
    return r.json()["access_token"]

def get_activities(days=180):
    token = get_access_token()
    after = int((datetime.now() - timedelta(days=days)).timestamp())
    activities = []
    page = 1
    
    while True:
        r = requests.get(
            "https://www.strava.com/api/v3/athlete/activities",
            headers={"Authorization": f"Bearer {token}"},
            params={"after": after, "per_page": 200, "page": page},
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if not data:
            break
        activities.extend(data)
        page += 1
    
    return activities

def get_activity_detail(activity_id):
    token = get_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    r = requests.get(
        f"https://www.strava.com/api/v3/activities/{activity_id}",
        headers=headers,
        timeout=10,
    )
    r.raise_for_status()
    return r.json()
