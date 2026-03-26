class VectorDB:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorDB, cls).__new__(cls)

            import chromadb
            from sentence_transformers import SentenceTransformer

            cls._instance.client = chromadb.Client()
            cls._instance.collection = cls._instance.client.get_or_create_collection("pharma")
            cls._instance.model = SentenceTransformer("paraphrase-MiniLM-L3-v2")

        return cls._instance

    def add_documents(self, docs):
        try:
            ids = [f"doc-{i}" for i in range(len(docs))]
            embeddings = self.model.encode(docs).tolist()
            self.collection.add(documents=docs, ids=ids, embeddings=embeddings)
        except Exception as e:
            print("VectorDB add_documents error:", e)

    def query(self, query_text: str, n_results: int = 5):
        try:
            results = self.collection.query(query_texts=[query_text], n_results=n_results)
            return results.get("documents", [[]])[0]
        except Exception as e:
            print("VectorDB query error:", e)
            return []