from pageindex import PageIndexClient
import fitz
from dotenv import load_dotenv
import os
import json, glob, time

# Load .env
load_dotenv()


class PageIndex:

    def __init__(self):

        self.doc_id = None
        # Loading API KEY
        PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")

        # Initializing Page index client
        print("Initializing Page index...")
        self.pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)

    def index_page(self, path):

        result = self.pi_client.submit_document(path)
        self.doc_id = result["doc_id"]
        print(f"Generated document ID : {self.doc_id}")

        return self.doc_id

    def get_document_structure(self, doc_id):

        while True:
            status = self.pi_client.get_document(doc_id)["status"]
            print(status)

            if status == "completed":
                print("Document processing completed...")
                return self.pi_client.get_tree(doc_id, node_summary=True)
            
            print("Still processing... waiting 5 sec")
            time.sleep(5)

        return retreived_tree
