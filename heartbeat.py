#!/usr/bin/env python3
"""Heartbeat diario: evaluación + envío a email (via gog)"""

import json
import sys
import logging
import subprocess
import os

from datetime import datetime
from pathlib import Path
from coach_session import CoachSession

log_path = Path(__file__).parent / "heartbeat.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler(log_path), logging.StreamHandler()],
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=" * 60)
    logger.info("STRAVA COACH HEARTBEAT")
    logger.info("=" * 60)
    
    try:
        coach = CoachSession()
        assessment = coach.daily_assessment()
        
        # Generar HTML
        rec_emoji = {
            "intensidad": "⚡",
            "entreno_normal": "💪",
            "rodaje_suave": "🚴",
            "descanso": "😴",
        }
        emoji = rec_emoji.get(assessment['recommendation'], "🎯")
        
        html = f"""
<html>
<body style="font-family: Arial; background-color: #f5f5f5; padding: 20px;">
  <div style="max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px;">
    <h1 style="color: #333;">{emoji} Strava Coach — {assessment['date']}</h1>
    
    <h2 style="color: #2ecc71; text-transform: uppercase;">{assessment['recommendation'].replace('_', ' ')}</h2>
    
    <div style="background: #f9f9f9; padding: 15px; border-left: 4px solid #3498db; margin: 20px 0;">
      <p style="margin: 5px 0;"><strong>CTL (Fitness):</strong> {assessment['ctl']}</p>
      <p style="margin: 5px 0;"><strong>ATL (Fatiga):</strong> {assessment['atl']}</p>
      <p style="margin: 5px 0;"><strong>TSB (Forma):</strong> {assessment['tsb']}</p>
    </div>
    
    {f'<p style="margin: 10px 0;"><strong>HRV:</strong> {assessment["hrv"]}</p>' if assessment['hrv'] else ''}
    
    <p style="margin: 10px 0;"><strong>Última semana:</strong> {assessment['last_week_km']} km en {assessment['last_week_sessions']} sesiones</p>
    
    {f'<div style="background: #fff3cd; padding: 10px; border-left: 4px solid #ffc107; margin: 20px 0;"><strong>⚠️ Alertas:</strong><ul>{chr(10).join([f"<li>{a}</li>" for a in assessment["alerts"]])}</ul></div>' if assessment['alerts'] else ''}
    
    <p style="color: #666; font-size: 12px; margin-top: 30px;">
      <em>Strava Coach · Evaluación automática basada en tus datos de Strava</em>
    </p>
  </div>
</body>
</html>
"""
        
        logger.info(f"✅ Assessment complete")
        logger.info(f"   CTL: {assessment['ctl']} | ATL: {assessment['atl']} | TSB: {assessment['tsb']}")
        logger.info(f"   Recomendación: {assessment['recommendation']}")
        
        # Enviar via gog
        send_email_gog(assessment['date'], html)
        
        return 0
    
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        return 1

def send_email_gog(date, html_content):
    """Envía email via gog (Google OAuth)"""
    try:
        # Configurar env vars para gog
        env = os.environ.copy()
        env["GOG_ACCOUNT"] = "vmontesinos@vmcmg.com"
        env["GOG_KEYRING_PASSWORD"] = "n0dy-gog-keyring"
        
        # Enviar via gog
        cmd = [
            "gog", "mail", "send",
            "-a", "vmontesinos@vmcmg.com",
            "--to", "vmontesinos@vmcmg.com",
            "--subject", f"⚡ Strava Coach — {date}",
            "--body-html", html_content,
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
        
        if result.returncode == 0:
            logger.info(f"✅ Email enviado a vmontesinos@vmcmg.com")
            logger.info(f"   {result.stdout.strip()}")
        else:
            logger.warning(f"⚠️ Error gog ({result.returncode}): {result.stderr}")
    
    except FileNotFoundError:
        logger.warning("⚠️ gog no encontrado")
    except subprocess.TimeoutExpired:
        logger.warning("⚠️ Timeout al enviar email")
    except Exception as e:
        logger.warning(f"⚠️ No se pudo enviar email: {e}")

if __name__ == "__main__":
    sys.exit(main())
