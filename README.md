# skill-strava-coach

OpenClaw SKILL: Entrenador deportivo personal con análisis automático de Strava.

## Qué Hace

- **Heartbeat diario** (08:00 CEST): Evalúa tu forma y envía email con análisis
- **Cálculos**: CTL (fitness 42d), ATL (fatiga 7d), TSB (forma)
- **Consultas**: Pregunta al coach sobre km, mejores rodadas, cómo estás
- **Datos**: Todo de Strava API (actividades, HR, potencia)

## Instalación

```bash
cd skills/strava-coach/
./setup.sh
```

## Archivos

- `SKILL.md` — Rol y documentación
- `strava_api.py` — Acceso OAuth a Strava
- `analyzer.py` — Cálculos TSS, CTL/ATL/TSB
- `coach_session.py` — Evaluación diaria
- `decision_log.py` — Registro de decisiones
- `heartbeat.py` — Ejecución automática + email
- `config.example.json` — Template de configuración

## Configuración

Copiar `config.example.json` a `config.json` y rellenar:
- Credenciales Strava (client_id, client_secret, refresh_token)
- Parámetros del atleta (FTP, LTHR, HRV baseline)

## Uso

**Automático:** Cada mañana a las 08:00 CEST recibes email con análisis.

**Manual:** Pregunta al coach en Telegram/OpenClaw:
- "¿Cuántos km hice?"
- "¿Mejor rodada?"
- "¿Cómo estoy?"

## Crontab

```
0 6 * * * /usr/bin/python3 /path/to/heartbeat.py
```

---

_Mayo 2026 · Skill OpenClaw_
