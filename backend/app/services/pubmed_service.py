import requests
import xml.etree.ElementTree as ET

class PubMedService:
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

    def search(self, query: str, max_results=5):
        url = f"{self.BASE_URL}esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "json"
        }

        res = requests.get(url, params=params)
        return res.json()["esearchresult"]["idlist"]

    def fetch_details(self, ids):
        url = f"{self.BASE_URL}efetch.fcgi"
        params = {
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml"
        }

        res = requests.get(url, params=params)
        return res.text

    # ✅ FIXED: now inside class
    def parse_abstracts(self, xml_data):
        root = ET.fromstring(xml_data)
        results = []

        for article in root.findall(".//PubmedArticle"):
            try:
                title = article.find(".//ArticleTitle")
                abstract = article.find(".//Abstract/AbstractText")

                if title is not None and abstract is not None:
                    results.append(f"{title.text}. {abstract.text}")

            except:
                continue

        return results