from pageindex import PageIndexClient
import fitz
from dotenv import load_dotenv
import os
import json

# Load .env
load_dotenv()

class PageIndex:

    def __init__(self):

        self.doc_id = None
        # Loading API KEY 
        PAGEINDEX_API_KEY = os.getenv("PAGEINDEX_API_KEY")
        # print(PAGEINDEX_API_KEY)

        # Initializing Page index client 
        print("Initializing Page index...")
        self.pi_client = PageIndexClient(api_key=PAGEINDEX_API_KEY)

    def load_pdf(self):

        # Importing raw pdf data
        print("loading PDF data...")
        doc = fitz.open("./raw_data/SEBI_guidlines.pdf")

        # for page in doc:
        #     text = page.get_text()
        #     print(text)

    def index_page(self):

        result = self.pi_client.submit_document("./raw_data/SEBI_guidlines.pdf")
        self.doc_id = result["doc_id"]

        status = self.pi_client.get_document(self.doc_id)["status"]
        if status == "completed":
            print('Document processing completed')

        print(f"Document ID : {self.doc_id}")

        # SAve full response to JSON file
        print("Saving doc ID to JSON file...")
        with open(f"./structured_pageindex_data/doc_id_{self.doc_id}.json", "w") as f:
            json.dump(result, f, indent=4)

    def get_document_structure(self):

        # fetching document with doc ID
        self.doc_id = "pi-cmnpq1ct10cr301qvjud97gv7"
        print(f"Using document ID : {self.doc_id}")
        # print(self.doc_id,self.pi_client)
        tree = self.pi_client.get_tree(self.doc_id, node_summary = True)
        pageindex_tree = tree.get("result", [])
        print(json.dumps(pageindex_tree if pageindex_tree else {}, indent=2))
        
        print("Saving Tree Stucture to JSON file...")
        retreived_tree = pageindex_tree if pageindex_tree else {}
        with open(f"./structured_pageindex_data/doc_tree_{self.doc_id}.json", "w") as f:
            json.dump(retreived_tree , f, indent=2)





