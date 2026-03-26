from app.agents.base_agent import BaseAgent
from app.agents.clinical_agent import ClinicalAgent
from app.agents.composition_agent import CompositionAgent
from app.agents.conflict_agent import ConflictAgent
from app.agents.interaction_agent import InteractionAgent
from app.agents.patent_agent import PatentAgent
from app.agents.regulatory_agent import RegulatoryAgent
from app.agents.safety_agent import SafetyAgent
from app.agents.side_effect_agent import SideEffectAgent
from app.agents.validation_agent import ValidationAgent
from app.services.extraction_service import ExtractionService
from app.services.mechanism_analyzer import MechanismAnalyzer
from app.services.memory_service import MemoryService
from app.services.pubmed_service import PubMedService
from app.services.vector_db import VectorDB

import concurrent.futures


class ResearchAgent(BaseAgent):

    def __init__(self):
        self.pubmed = PubMedService()
        self.vectordb = VectorDB()
        self.extractor = ExtractionService()
        self.validator = ValidationAgent()
        self.conflict_detector = ConflictAgent()
        self.safety_agent = SafetyAgent()
        self.side_effect_agent = SideEffectAgent()
        self.patent_agent = PatentAgent()
        self.regulatory_agent = RegulatoryAgent()
        self.interaction_agent = InteractionAgent()
        self.clinical_agent = ClinicalAgent()
        self.mechanism_analyzer = MechanismAnalyzer()
        self.composition_agent = CompositionAgent()
        self.memory = MemoryService()

    def safe_run(self, agent, input_data):
        try:
            return agent.run(input_data)
        except Exception as e:
            print(f"{agent.__class__.__name__} failed:", e)
            return {}

    def run(self, input_data: dict) -> dict:
        try:
            query = input_data.get("query")

            if not query:
                return {"status": "error", "result": "Query required"}

            # Memory
            past_runs = self.memory.get_similar_runs(query)

            ids = self.pubmed.search(query)
            raw_data = self.pubmed.fetch_details(ids)
            parsed_docs = self.pubmed.parse_abstracts(raw_data)

            if not parsed_docs:
                return {"status": "warning", "result": "No data"}

            self.vectordb.add_documents(parsed_docs)
            raw_results = self.vectordb.query(query)
            results = raw_results or parsed_docs

            claims = self.extractor.extract_claims(results)
            validation = self.validator.run(claims)
            valid_claims = validation["valid_claims"]
            weak_claims = validation["weak_claims"]

            if not valid_claims and not weak_claims:
                return {"status": "warning", "result": "No analyzable claims"}

            summary = self.extractor.build_summary(valid_claims or weak_claims)
            conflicts = self.conflict_detector.run(valid_claims)

            # Parallel execution
            with concurrent.futures.ThreadPoolExecutor() as executor:
                safety = executor.submit(self.safe_run, self.safety_agent, query)
                side = executor.submit(self.safe_run, self.side_effect_agent, query)
                patent = executor.submit(self.safe_run, self.patent_agent, query)
                reg = executor.submit(self.safe_run, self.regulatory_agent, query)
                inter = executor.submit(self.safe_run, self.interaction_agent, query)
                clinical = executor.submit(self.safe_run, self.clinical_agent, query)
                composition = executor.submit(self.composition_agent.infer, query, valid_claims)

                safety = safety.result()
                side_effects = side.result()
                patent = patent.result()
                regulatory = reg.result()
                interaction = inter.result()
                clinical = clinical.result()
                composition = composition.result()

            mechanisms = self.mechanism_analyzer.analyze(valid_claims)
            mechanism_summary = "; ".join(mechanisms) if mechanisms else "No mechanism inferred"

            efficacy_score = self.calculate_efficacy(valid_claims)
            risk_score = safety.get("risk_score", 0)
            safety_score = max(0.0, 1.0 - risk_score)
            clinical_score = clinical.get("evidence_score", 0)

            final_score = min(1.0, round(
                efficacy_score * 0.45 +
                clinical_score * 0.35 +
                safety_score * 0.20, 2
            ))

            if not clinical.get("trials"):
                final_score = round(final_score * 0.85, 2)

            confidence = min(1.0, (
                len(valid_claims) * 0.2 +
                clinical_score * 0.4 +
                (1 - risk_score) * 0.4
            ))

            if not clinical.get("trials"):
                confidence = max(0.0, confidence - 0.1)
            if not safety.get("adverse_events"):
                confidence = max(0.0, confidence - 0.1)

            explanation = self.build_explanation(
                efficacy_score,
                safety_score,
                clinical_score,
                mechanisms,
                confidence,
                sources_present={
                    "PubMed": bool(valid_claims),
                    "Clinical Trials": bool(clinical.get("trials")),
                    "FDA": bool(safety.get("adverse_events"))
                }
            )

            self.memory.save_run({
                "query": query,
                "summary": summary,
                "score": final_score
            })

            risk_level = "low"
            if risk_score >= 0.5:
                risk_level = "high"
            elif risk_score >= 0.25:
                risk_level = "medium"

            return {
                "summary": summary,
                "mechanism_summary": mechanism_summary,
                "mechanisms": mechanisms,
                "composition": composition,
                "valid_claims": valid_claims,
                "weak_claims": weak_claims,
                "conflicts": conflicts.get("conflicts", []),

                "safety": safety,
                "side_effects": side_effects,
                "clinical_trials": clinical,

                "scores": {
                    "efficacy_score": efficacy_score,
                    "safety_score": safety_score,
                    "clinical_score": clinical_score,
                    "risk_level": risk_level
                },

                "final_score": final_score,
                "confidence": confidence,
                "past_runs_used": len(past_runs),
                "explanation": explanation,

                "patent": patent,
                "regulatory": regulatory,
                "interactions": interaction,

                "status": "success"
            }

        except Exception as e:
            print("ERROR:", e)
            return {"status": "error", "message": str(e)}

    def calculate_efficacy(self, claims):
        score = 0

        for c in claims:
            text = c.get("claim") if isinstance(c, dict) else str(c)
            c_lower = text.lower()

            if "inhibit" in c_lower or "block" in c_lower:
                score += 0.3
            if "reduce inflammation" in c_lower or "anti-inflammatory" in c_lower:
                score += 0.3
            if "clinical" in c_lower or "trial" in c_lower or "phase" in c_lower:
                score += 0.4

        return min(1.0, score)

    def build_explanation(self, efficacy_score, safety_score, clinical_score, mechanisms, confidence, sources_present):
        reasons = []
        warnings = []

        if efficacy_score:
            reasons.append(f"Mechanistic signals support efficacy ({efficacy_score:.2f})")
        if clinical_score:
            reasons.append(f"Clinical evidence contributes {clinical_score:.2f}")
        else:
            warnings.append("No clinical trial data found")
        if safety_score < 0.6:
            warnings.append("Safety signals reduce confidence")

        why = "; ".join(reasons) if reasons else "Limited evidence available"
        based_on = [name for name, present in sources_present.items() if present]

        return {
            "why": why,
            "based_on": based_on or ["No reliable sources"],
            "warnings": warnings
        }