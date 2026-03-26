import json
import os

class MemoryService:

    FILE_PATH = "memory_store.json"

    def __init__(self):
        if not os.path.exists(self.FILE_PATH):
            with open(self.FILE_PATH, "w") as f:
                json.dump([], f)

    def save_run(self, data: dict):
        with open(self.FILE_PATH, "r") as f:
            memory = json.load(f)

        memory.append(data)

        with open(self.FILE_PATH, "w") as f:
            json.dump(memory, f, indent=2)

    def get_similar_runs(self, query: str):
        with open(self.FILE_PATH, "r") as f:
            memory = json.load(f)

        results = []

        for item in memory:
            if query.lower() in item.get("query", "").lower():
                results.append(item)

        return results[-3:]