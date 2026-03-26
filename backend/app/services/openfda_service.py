import requests

class OpenFDAService:

    BASE_URL = "https://api.fda.gov/drug/event.json"

    def get_adverse_events(self, drug_name: str):
        try:
            params = {
                "search": f'patient.drug.medicinalproduct:"{drug_name}"',
                "limit": 5
            }

            res = requests.get(self.BASE_URL, params=params, timeout=10)
            res.raise_for_status()

            data = res.json()

            results = []

            for item in data.get("results", []):
                reactions = item.get("patient", {}).get("reaction", [])

                for r in reactions:
                    results.append(r.get("reactionmeddrapt", ""))

            return list(set(results))

        except Exception as e:
            print("OpenFDA error:", e)
            return []