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
    
    # Reference Document ID
    ref_retreived_tree = doc_index.get_document_structure("pi-cmo74lyqu04c601pli3m6bc2j")
    
    # Target Document ID
    comp_retreived_tree = doc_index.get_document_structure("pi-cmo74m8bb04ca01plpll61edm")

    return ref_retreived_tree, comp_retreived_tree
