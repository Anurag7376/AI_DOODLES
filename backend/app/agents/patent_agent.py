from app.agents.base_agent import BaseAgent

class PatentAgent(BaseAgent):

    def run(self, drug_name: str) -> dict:
        # mock logic (we'll improve later)
        if "aspirin" in drug_name.lower():
            return {
                "patent_status": "expired",
                "risk": "low"
            }

        return {
            "patent_status": "unknown",
            "risk": "medium"
        }