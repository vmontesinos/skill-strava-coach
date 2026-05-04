"""Sesión del coach: evaluación diaria"""

from analyzer import calculate_load, query_last_week, calculate_tss
from strava_api import get_activities

class CoachSession:
    def daily_assessment(self, hrv=None):
        """Evaluación diaria completa"""
        load = calculate_load(seed_days=180)
        week = query_last_week()
        
        tsb = load["tsb"]
        atl = load["atl"]
        
        # Decisión basada en TSB
        if tsb > 15:
            rec = "intensidad"
            level = "muy_fresco"
        elif tsb > 0:
            rec = "entreno_normal"
            level = "fresco"
        elif tsb > -10:
            rec = "entreno_normal"
            level = "optimo"
        elif tsb > -20:
            rec = "rodaje_suave"
            level = "fatigado"
        else:
            rec = "descanso"
            level = "muy_fatigado"
        
        # Ajustar por HRV si existe
        alerts = []
        if hrv and hrv < 50:
            alerts.append("⚠️ HRV bajo (posible fatiga/enfermedad)")
            if rec in ("intensidad", "entreno_normal"):
                rec = "rodaje_suave"
        
        return {
            "date": str(__import__('datetime').datetime.now().date()),
            "ctl": load["ctl"],
            "atl": load["atl"],
            "tsb": tsb,
            "hrv": hrv,
            "level": level,
            "recommendation": rec,
            "last_week_km": week["total_km"],
            "last_week_sessions": week["sessions"],
            "alerts": alerts,
        }
