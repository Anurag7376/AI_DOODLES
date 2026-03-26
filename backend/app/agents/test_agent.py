from app.agents.base_agent import BaseAgent

class TestAgent(BaseAgent):

    def run(self, input_data: dict) -> dict:
        return {
            "result": f"Processed input: {input_data}",
            "confidence": 0.95,
            "sources": ["internal"],
            "status": "success"
        }