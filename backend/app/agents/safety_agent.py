from app.agents.base_agent import BaseAgent
from app.services.openfda_service import OpenFDAService

class SafetyAgent(BaseAgent):

    def __init__(self):
        self.fda = OpenFDAService()

    def run(self, drug_name: str) -> dict:
        adverse_events = self.fda.get_adverse_events(drug_name)

        risk_score = min(1.0, len(adverse_events) * 0.05)

        return {
            "adverse_events": adverse_events[:5],
            "risk_score": risk_score
        }