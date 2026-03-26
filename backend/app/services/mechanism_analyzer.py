class MechanismAnalyzer:
    """Extracts plausible mechanisms of action from validated claims."""

    def analyze(self, claims):
        mechanisms = []

        for c in claims:
            text = c.get("claim") if isinstance(c, dict) else str(c)
            lower = text.lower()

            if "cox" in lower or "cyclooxygenase" in lower:
                mechanisms.append("Cyclooxygenase inhibition")
            if "prostaglandin" in lower:
                mechanisms.append("Prostaglandin suppression")
            if "nf-kb" in lower or "nfkb" in lower:
                mechanisms.append("NF-kB pathway modulation")
            if "kinase" in lower:
                mechanisms.append("Kinase pathway inhibition")
            if "anti-inflammatory" in lower or "reduce inflammation" in lower:
                mechanisms.append("Anti-inflammatory activity")

        return sorted(set(mechanisms))
