from app.agents.base_agent import BaseAgent

class InteractionAgent(BaseAgent):

    def run(self, drug_name: str) -> dict:
        # mock interaction logic
        if drug_name.lower() == "aspirin":
            return {
                "interactions": ["warfarin", "alcohol"],
                "severity": "high"
            }

        return {
            "interactions": [],
            "severity": "low"
        }