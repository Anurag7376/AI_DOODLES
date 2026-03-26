from app.agents.base_agent import BaseAgent

class RegulatoryAgent(BaseAgent):

    def run(self, drug_name: str) -> dict:
        approved_drugs = ["aspirin", "ibuprofen", "paracetamol"]

        if drug_name.lower() in approved_drugs:
            return {
                "approval_status": "approved",
                "confidence": 0.9
            }

        return {
            "approval_status": "unknown",
            "confidence": 0.5
        }