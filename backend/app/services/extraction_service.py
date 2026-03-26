import re
from typing import List, Dict, Any


class ExtractionService:
    """Lightweight pattern-based extractor for mechanistic claims."""

    MECHANISM_HINTS = ["inhibit", "block", "antagonist", "agonist", "suppress"]
    ENZYME_HINTS = ["cox", "cyclooxygenase", "kinase", "jak", "tyrosine", "mapk"]
    PATHWAY_HINTS = ["nf-kb", "nfkb", "nfκb", "prostaglandin", "cytokine", "interleukin"]
    EFFECT_HINTS = ["anti-inflammatory", "reduce inflammation", "analgesic", "pain", "fever"]
    CLINICAL_HINTS = ["phase", "trial", "clinical", "study", "randomized"]

    def extract_claims(self, docs: List[str]) -> List[Dict[str, Any]]:
        claims: List[Dict[str, Any]] = []

        for doc in docs:
            sentences = re.split(r"\.\s+", doc)

            for s in sentences:
                sentence = s.strip()
                if len(sentence) < 40:
                    continue

                lower = sentence.lower()
                signals = self._detect_signals(lower)
                if not signals:
                    continue

                evidence = self._evidence_hint(lower)
                confidence = self._claim_confidence(signals, lower)

                claims.append({
                    "id": f"claim-{len(claims) + 1}",
                    "claim": sentence,
                    "evidence": evidence,
                    "signals": signals,
                    "confidence": confidence
                })

                if len(claims) >= 10:
                    break

        return claims

    def _detect_signals(self, text: str) -> List[str]:
        signals: List[str] = []

        if any(k in text for k in self.MECHANISM_HINTS):
            signals.append("mechanism")
        if any(k in text for k in self.ENZYME_HINTS):
            signals.append("enzyme_inhibition")
        if any(k in text for k in self.PATHWAY_HINTS):
            signals.append("pathway_modulation")
        if any(k in text for k in self.EFFECT_HINTS):
            signals.append("therapeutic_effect")
        if any(k in text for k in self.CLINICAL_HINTS):
            signals.append("clinical_reference")

        return signals

    def _evidence_hint(self, text: str) -> str:
        if "phase 3" in text:
            return "Phase 3 clinical signal"
        if "phase 2" in text:
            return "Phase 2 clinical signal"
        if "trial" in text or "study" in text:
            return "Clinical study reference"
        if "inhibit" in text or "block" in text:
            return "Mechanism inhibition signal"
        return "Literature derived"

    def _claim_confidence(self, signals: List[str], text: str) -> float:
        base = 0.15 * len(signals)
        if "clinical" in text or "trial" in text:
            base += 0.15
        if len(text) > 140:
            base += 0.05
        return round(min(1.0, base), 2)

    def build_summary(self, claims: List[Dict[str, Any]]) -> str:
        if not claims:
            return "No strong mechanism identified"

        lead = claims[0]
        hints = lead.get("signals", [])
        hint_text = ", ".join(hints) if hints else "mechanism"
        return f"Primary signal: {hint_text}. Key claim: {lead.get('claim')}"