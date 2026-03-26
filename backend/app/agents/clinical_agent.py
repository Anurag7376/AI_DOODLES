from app.agents.base_agent import BaseAgent
from app.services.clinical_trials_service import ClinicalTrialsService

class ClinicalAgent(BaseAgent):

    def __init__(self):
        self.ct = ClinicalTrialsService()

    def run(self, drug_name: str) -> dict:
        trials = self.ct.search_trials(drug_name)

        phases = [t.get("phase") for t in trials if t.get("phase")]

        evidence_score = 0.0
        if phases:
            if any("Phase 3" in str(p) for p in phases):
                evidence_score = 0.9
            elif any("Phase 2" in str(p) for p in phases):
                evidence_score = 0.7
            else:
                evidence_score = 0.5

        return {
            "trials": trials,
            "evidence_score": evidence_score
        }