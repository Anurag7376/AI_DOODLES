import requests

class ClinicalTrialsService:

    BASE_URL = "https://clinicaltrials.gov/api/v2/studies"

    def search_trials(self, query: str):
        try:
            params = {
                "query.term": query,
                "pageSize": 5
            }

            res = requests.get(self.BASE_URL, params=params, timeout=10)
            res.raise_for_status()

            data = res.json()

            trials = []

            for study in data.get("studies", []):
                info = study.get("protocolSection", {})
                trials.append({
                    "title": info.get("identificationModule", {}).get("briefTitle"),
                    "phase": info.get("designModule", {}).get("phases"),
                    "status": info.get("statusModule", {}).get("overallStatus")
                })

            return trials

        except Exception as e:
            print("ClinicalTrials error:", e)
            return []