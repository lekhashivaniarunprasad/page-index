from services.section_summary import summary_tree
from services.indexing_docs import process_docs, process_docs_test
from services.section_matches import matching_tree
from services.section_missing import missing_tree
from services.section_contradiction import contradictions_tree
import json

# Used for comparing documents based on Matches, Missiing sections and Contractions

def comparator(ref_doc, comp_doc):
    
    # Fetching the Tree from Page Index
    ref_doc_tree, comp_doc_tree = process_docs_test(ref_doc, comp_doc)
    
    # Summerizing Reference and companys document. 
    
    ref_doc_summary = summary_tree(ref_doc_tree)
    comp_doc_summary = summary_tree(comp_doc_tree)
    
    # Matching Reference in companys document. 
    
    matching_in_docs = matching_tree(ref_doc_tree, comp_doc_tree)
    
    # Missing Reference in companys document. 
    
    missing_in_docs = missing_tree(ref_doc_tree, comp_doc_tree)
    
    # Contradictions in companys document. 
    
    contradictions_in_docs = contradictions_tree(ref_doc_tree, comp_doc_tree)

    # return ref_doc_tree, comp_doc_tree
    return (
        ref_doc_summary,
        comp_doc_summary,
        matching_in_docs,
        missing_in_docs,
        contradictions_in_docs, 
        json.dumps(ref_doc_tree, indent = 4), 
        json.dumps(comp_doc_tree, indent = 4)
    )

