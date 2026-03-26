from app.agents.base_agent import BaseAgent
from app.services.openfda_service import OpenFDAService

class SideEffectAgent(BaseAgent):

    def __init__(self):
        self.fda = OpenFDAService()

    def run(self, drug_name: str) -> dict:
        effects = self.fda.get_adverse_events(drug_name)

        severity = "low"
        if len(effects) > 10:
            severity = "high"
        elif len(effects) > 5:
            severity = "medium"

        return {
            "side_effects": effects[:5],
            "severity": severity
        }