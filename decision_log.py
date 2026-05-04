"""Registro simple de decisiones"""

import json
from pathlib import Path
from datetime import datetime

class DecisionLog:
    def __init__(self):
        self.log_path = Path(__file__).parent / ".decision_log.json"
        if not self.log_path.exists():
            self.log_path.write_text("[]")
    
    def record(self, recommendation, ctl, atl, tsb, hrv=None):
        """Registra una decisión"""
        log = json.loads(self.log_path.read_text())
        log.append({
            "date": str(datetime.now().date()),
            "recommendation": recommendation,
            "metrics": {"ctl": ctl, "atl": atl, "tsb": tsb, "hrv": hrv},
        })
        self.log_path.write_text(json.dumps(log, indent=2))
