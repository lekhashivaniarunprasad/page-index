from services.section_summary import summary_tree
from services.indexing_docs import process_docs, process_docs_test
from services.section_matches import matching_tree
from services.section_missing import missing_tree
from services.section_contradiction import contradictions_tree
from services.helper import save_all_results, extract_short_conclusions, clean_llm_output
import json, os, ast
from datetime import datetime
import uuid

# Used for comparing documents based on Matches, Missiing sections and Contractions

def comparator(ref_doc, comp_doc):

    # Enter only if comparison tree doesn't exists in folder.
    file_path = "data_json/comparison.json"
    if not os.path.exists(file_path):
            
        # Step 1: Fetch Trees
        ref_doc_tree, comp_doc_tree = process_docs_test(ref_doc, comp_doc)

        # Step 2: Summaries
        ref_doc_summary = summary_tree(ref_doc_tree)
        comp_doc_summary = summary_tree(comp_doc_tree)

        # Step 3: Comparison
        matching_in_docs = matching_tree(ref_doc_tree, comp_doc_tree)
        missing_in_docs = missing_tree(ref_doc_tree, comp_doc_tree)
        contradictions_in_docs = contradictions_tree(ref_doc_tree, comp_doc_tree)

        # Step 4: Prepare Full Save Object (IMPORTANT 🔥)
        save_payload = {
            # "run_id": str(uuid.uuid4())[:8],
            # "timestamp": datetime.now().isoformat(),

            "reference_document": ref_doc_tree,
            "target_document": comp_doc_tree,

            "summaries": {
                "reference": ref_doc_summary,
                "target": comp_doc_summary
            },

            "results": {
                "matches": clean_llm_output(matching_in_docs),
                "missing": clean_llm_output(missing_in_docs),
                "contradictions": clean_llm_output(contradictions_in_docs)
            }
        }

        # Step 5: Save
        save_all_results(save_payload)
        comparison_data = save_payload
    
    else:
        print("✅ Comparison JSON Tree File exists. Loading...")

        with open(file_path, "r", encoding="utf-8") as f:
            comparison_data = json.load(f)
        

    # 1. Summaries
    ref_doc_summary = comparison_data["summaries"]["reference"]
    comp_doc_summary = comparison_data["summaries"]["target"]


    # 2. Results  
                 
    contradictions_in_docs = comparison_data["results"]["contradictions"]  


    # 3. Trees (full document structure)
    ref_doc_tree = comparison_data["reference_document"]["result"]
    comp_doc_tree = comparison_data["target_document"]["result"]

    # 4. Formating matching section
    matching_in_docs = comparison_data["results"]["matches"] 
    if isinstance(matching_in_docs, str):
        try:
            matching_in_docs = json.loads(matching_in_docs)
        except json.JSONDecodeError:
            matching_in_docs = ast.literal_eval(matching_in_docs)
        
    # 5. Formating Missing section
    missing_in_docs = comparison_data["results"]["missing"] 
    if isinstance(missing_in_docs, str):
        try:
            missing_in_docs = json.loads(missing_in_docs)
        except json.JSONDecodeError:
            missing_in_docs = ast.literal_eval(missing_in_docs)
    
    contradictions_json = json.dumps(contradictions_in_docs, indent=4)

    ref_tree_json = json.dumps(ref_doc_tree, indent=4)
    comp_tree_json = json.dumps(comp_doc_tree, indent=4)

    
    # Step 6: Return for UI 
    return (
        ref_doc_summary,
        comp_doc_summary,
        extract_short_conclusions(matching_in_docs),  
        extract_short_conclusions(missing_in_docs),
        contradictions_in_docs,
        ref_tree_json,
        comp_tree_json
    )