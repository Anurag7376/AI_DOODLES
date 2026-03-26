from app.agents.base_agent import BaseAgent


class ValidationAgent(BaseAgent):
    """Filters extracted claims into valid vs weak based on mechanistic signals."""

    def run(self, claims: list) -> dict:
        valid = []
        weak = []

        for c in claims:
            text = c.get("claim") if isinstance(c, dict) else str(c)
            lower = text.lower()
            score = 0

            if len(text) > 80:
                score += 1
            if any(k in lower for k in ["inhibit", "mechanism", "reduce", "increase", "block"]):
                score += 1
            if "study" in lower or "trial" in lower or "phase" in lower:
                score += 1

            payload = c if isinstance(c, dict) else {
                "id": f"claim-{len(valid) + len(weak) + 1}",
                "claim": text,
                "evidence": "Literature derived",
                "signals": [],
                "confidence": 0.25
            }

            payload_conf = payload.get("confidence", 0.0)
            payload["confidence"] = round(min(1.0, payload_conf + 0.1 * score), 2)

            if score >= 2:
                valid.append(payload)
            else:
                weak.append(payload)

        return {
            "valid_claims": valid,
            "weak_claims": weak
        }