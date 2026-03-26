from app.agents.base_agent import BaseAgent


class CompositionAgent(BaseAgent):
    """Infers likely compound identity and class from query and claims."""

    def infer(self, query: str, claims) -> dict:
        if "aspirin" in query.lower():
            return {
                "compound": "Acetylsalicylic acid",
                "class": "NSAID",
                "mechanism": "COX inhibitor"
            }

        if any("nsaid" in (c.get("claim", "").lower() if isinstance(c, dict) else str(c).lower()) for c in claims):
            return {
                "compound": "NSAID-like molecule",
                "class": "NSAID",
                "mechanism": "Cyclooxygenase inhibitor"
            }

        return {
            "compound": "Unknown",
            "class": "Unknown",
            "mechanism": "Unknown"
        }

    def run(self, input_data: dict) -> dict:
        query = input_data.get("query", "") if isinstance(input_data, dict) else str(input_data)
        claims = input_data.get("claims", []) if isinstance(input_data, dict) else []
        return self.infer(query, claims)
