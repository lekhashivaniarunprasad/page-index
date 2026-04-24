from pageindex import PageIndexClient
import fitz
from dotenv import load_dotenv
import os
import json, glob
from page_index.page_indexing import PageIndex

# Load .env
load_dotenv()

def indexing_documents(doc_path):

    # indexing the data using Page Index API

    doc_index = PageIndex()
    doc_id = doc_index.index_page(doc_path)
    retreived_tree = doc_index.get_document_structure(doc_id)

    print(30 * "-", "Retreived document tree Structure \n", json.dumps(retreived_tree, indent=2))

    return retreived_tree

# Compare both PDF

def process_docs(ref_doc, comp_doc):

    # Retreiving structured tree
    ref_retreived_tree = indexing_documents(ref_doc)
    comp_retreived_tree = indexing_documents(comp_doc)

    return ref_retreived_tree, comp_retreived_tree

# only for testing 

def process_docs_test(ref_doc, comp_doc):

    # # Retreiving structured tree
    doc_index = PageIndex()
    
    ref_retreived_tree = doc_index.get_document_structure("pi-cmocibfpa0j0t01nzoxtuq8j7")
    comp_retreived_tree = doc_index.get_document_structure("pi-cmnzmxzff0rc101pe1p9gwqv5")

    return ref_retreived_tree, comp_retreived_tree
