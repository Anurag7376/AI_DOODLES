from app.agents.base_agent import BaseAgent


class ConflictAgent(BaseAgent):
    """Detects simple textual contradictions between claims."""

    def run(self, claims: list) -> dict:
        conflicts = []

        for i in range(len(claims)):
            for j in range(i + 1, len(claims)):
                c1_text = claims[i].get("claim") if isinstance(claims[i], dict) else str(claims[i])
                c2_text = claims[j].get("claim") if isinstance(claims[j], dict) else str(claims[j])

                c1 = c1_text.lower()
                c2 = c2_text.lower()

                if ("increase" in c1 and "decrease" in c2) or ("inhibit" in c1 and "activate" in c2):
                    conflicts.append({
                        "id": f"conflict-{len(conflicts) + 1}",
                        "claim": c1_text,
                        "contradiction": c2_text,
                        "severity": "medium"
                    })

        return {
            "conflicts": conflicts
        }