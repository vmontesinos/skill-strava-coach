"""Cálculos de entrenamiento: TSS, CTL/ATL/TSB"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from strava_api import get_activities

_CONFIG_PATH = Path(__file__).parent / "config.json"

def _cfg():
    return json.loads(_CONFIG_PATH.read_text())

def calculate_tss(activity):
    """TSS de una actividad"""
    cfg = _cfg()["athlete"]
    sport = activity.get("sport_type", "")
    duration_h = activity.get("moving_time", 0) / 3600
    
    if duration_h == 0:
        return 0.0
    
    # Cycling con potencia
    if "Ride" in sport and activity.get("weighted_average_watts"):
        np = activity["weighted_average_watts"]
        ftp = cfg.get("ftp", 270)
        if_val = np / ftp if ftp > 0 else 0
        return round(duration_h * np * if_val * 100 / ftp, 1)
    
    # HR-based
    avg_hr = activity.get("average_heartrate")
    lthr = cfg.get("lthr", 168)
    if avg_hr and lthr > 0:
        hr_ratio = avg_hr / lthr
        return round(duration_h * (hr_ratio ** 2) * 100, 1)
    
    # Fallback
    suffer = activity.get("suffer_score", 0)
    return round(suffer * 0.85, 1) if suffer else 0.0

def calculate_load(seed_days=180):
    """CTL, ATL, TSB"""
    activities = get_activities(days=seed_days)
    today = datetime.now().date()
    
    daily_tss = {}
    for a in activities:
        date_str = a.get("start_date_local", "")[:10]
        if not date_str:
            continue
        try:
            date = datetime.strptime(date_str, "%Y-%m-%d").date()
            daily_tss[date] = daily_tss.get(date, 0) + calculate_tss(a)
        except ValueError:
            continue
    
    K_CTL, K_ATL = 42, 7
    ctl, atl = 0.0, 0.0
    
    for i in range(seed_days):
        day = today - timedelta(days=seed_days - 1 - i)
        tss = daily_tss.get(day, 0)
        ctl = (tss / K_CTL) + ctl * (1 - 1 / K_CTL)
        atl = (tss / K_ATL) + atl * (1 - 1 / K_ATL)
    
    return {
        "ctl": round(ctl, 1),
        "atl": round(atl, 1),
        "tsb": round(ctl - atl, 1),
    }

def query_last_week():
    """Últimos 7 días"""
    activities = get_activities(days=7)
    total_km = sum(a.get("distance", 0) for a in activities) / 1000
    total_tss = sum(calculate_tss(a) for a in activities)
    return {
        "total_km": round(total_km, 1),
        "sessions": len(activities),
        "total_tss": round(total_tss, 1),
    }

def query_best_workout(days=30):
    """Mejor TSS en los últimos N días"""
    activities = get_activities(days=days)
    if not activities:
        return {}
    best = max(activities, key=lambda a: calculate_tss(a))
    return {
        "name": best.get("name", ""),
        "date": best.get("start_date_local", "")[:10],
        "distance_km": round(best.get("distance", 0) / 1000, 2),
        "duration_min": round(best.get("moving_time", 0) / 60, 1),
        "elevation_m": int(best.get("total_elevation_gain", 0)),
        "tss": calculate_tss(best),
    }
