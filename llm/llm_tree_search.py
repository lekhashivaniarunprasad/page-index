from openai import OpenAI
from dotenv import load_dotenv
import os
import json, glob

load_dotenv()

class PageRetreival:

    def __init__(self):

        # Groq initialization
        self.client = OpenAI(
            # Loading key
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
        self.tree = None

    def load_tree(self):

        # lOading tree from directory

        try:
            # checking if the document already exists
            pattern = "./structured_pageindex_data/doc_tree_*.json"
            files = glob.glob(pattern)

            if not files:
                print("No matching doc_tree file found")
                return None

            file_path = files[0]
            print("Using file:", file_path)

            with open(file_path, "r") as f:
                tree = json.load(f)

            self.tree = tree
            # print("Document Tree :", data)

            return tree

        except FileNotFoundError:
            print(f"File not found: {file_path}")
            return None

    def llm_tree_search(self, query: str) -> dict:
        
        # print("Document Tree :", self.tree)
        
        # Compress tree and only send titles + Short summaries

        compressed_tree = []
        for n in self.tree:
            entry = {
                "node_id": n["node_id"],
                "title":   n["title"],
                "page":    n.get("page_index", "?"),
                "summary": n.get("text", "")[:150]  # first 150 chars
            }
            if n.get("nodes"):
                entry["children"] = compress(n["nodes"])
            compressed_tree.append(entry)

        # print(compressed_tree)
        # print(self.tree)

        prompt = f"""You are given a query and a document's tree structure (like a Table of Contents).
                    Your task: identify which node IDs most likely contain the answer to the query.
                    Think step-by-step about which sections are relevant.

                    Query: {query}

                    Document Tree:
                    {json.dumps(compressed_tree, indent=2)}

                    Reply ONLY in this exact JSON format:
                    {{
                    "thinking": "<your step-by-step reasoning>",
                    "node_list": ["node_id1", "node_id2"]
                    }}"""
        response = self.client.responses.create(
                input=prompt,
                model="openai/gpt-oss-20b",
            )
        print(response.output_text)

