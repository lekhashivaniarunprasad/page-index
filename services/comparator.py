from openai import OpenAI, AzureOpenAI
from dotenv import load_dotenv
from services.section_summary import summary_tree
from services.indexing_docs import process_docs_test, process_docs
from services.section_matches import matching_tree
from services.section_missing import missing_tree
from services.section_contradiction import contradictions_tree
from services.helper import (
    save_all_results,
    save_combined_report,
    build_combined_report,
    extract_short_conclusions,
    clean_llm_output,
    save_uploaded_file,
    safe_json_load,
    validate_basic_structure
)
import json, os

load_dotenv()

def comparator(ref_doc=None, comp_doc=None, file_path=None, custom_name=None):
    
    # ✅ Initialize ALL variables
    ref_doc_summary = ""
    comp_doc_summary = ""
    matching_in_docs = []
    missing_in_docs = []
    contradictions_in_docs = []
    ref_tree_json = {}
    comp_tree_json = {}
    
    # Groq AI CLient Initialization
    client = OpenAI(
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    
    # # AZURE GPT4 CLient Initialization
    # endpoint = "https://ashle-mo6ukpeo-eastus2.cognitiveservices.azure.com/"
    # model_name = "gpt-4o"
    # deployment = "gpt-4o"

    # subscription_key = os.getenv("AZURE_API_KEY")
    # api_version = "2024-12-01-preview"

    # client = AzureOpenAI(
    #     api_version=api_version,
    #     azure_endpoint=endpoint,
    #     api_key=subscription_key,
    # )
    
    if file_path:
        print("Using file_path:", file_path)
        print("✅ Using cached comparison data")
        with open(file_path, "r", encoding="utf-8") as f:
            comparison_data = json.load(f)
    else:
        if ref_doc is None and comp_doc is None:
            raise ValueError("Provide either file_path OR at least one document")

        # ✅ Only process if NOT None
        if ref_doc is not None and not isinstance(ref_doc, str):
            ref_doc = save_uploaded_file(ref_doc)

        if comp_doc is not None and not isinstance(comp_doc, str):
            comp_doc = save_uploaded_file(comp_doc)
        
        # Step 1: Trees 
        
        # Process the uploaded documents through the production flow
        ref_doc_tree, comp_doc_tree = process_docs(ref_doc, comp_doc)
        
        # Step 2: Summaries
        ref_doc_summary = summary_tree(ref_doc_tree, client)
        comp_doc_summary = summary_tree(comp_doc_tree, client)

        # Step 3: Comparison (LLM calls)
        matching_in_docs = matching_tree(ref_doc_tree, comp_doc_tree, client)
        missing_in_docs = missing_tree(ref_doc_tree, comp_doc_tree, client)
        contradictions_in_docs = contradictions_tree(ref_doc_tree, comp_doc_tree, client)

        # ✅ Step 4: Clean + Normalize ONCE
        save_payload = {
            "reference_document": clean_llm_output(ref_doc_tree),
            "target_document": clean_llm_output(comp_doc_tree),

            "summaries": {
                "reference": clean_llm_output(ref_doc_summary),
                "target": clean_llm_output(comp_doc_summary)
            },

            "results": {
                "matches": safe_json_load(clean_llm_output(matching_in_docs)),
                "missing": safe_json_load(clean_llm_output(missing_in_docs)),
                "contradictions": safe_json_load(clean_llm_output(contradictions_in_docs))
            }
        }

        save_all_results(save_payload, custom_name)
        save_combined_report(save_payload, custom_name)
        comparison_data = save_payload

    combined_report = ""

    # Validate if LLM generated structure is valid
    if validate_basic_structure(comparison_data):
        # ✅ 3. Extract safely (NO json.loads anywhere below)

        ref_doc_summary = comparison_data["summaries"]["reference"]
        comp_doc_summary = comparison_data["summaries"]["target"]

        ref_doc_tree = comparison_data["reference_document"]["result"]
        comp_doc_tree = comparison_data["target_document"]["result"]

        # ✅ Always normalized (list guaranteed)
        matching_in_docs = safe_json_load(comparison_data["results"]["matches"])
        missing_in_docs = safe_json_load(comparison_data["results"]["missing"])
        contradictions_in_docs = safe_json_load(comparison_data["results"]["contradictions"])

        # ✅ Convert trees for UI
        ref_tree_json = json.dumps(ref_doc_tree, indent=4)
        comp_tree_json = json.dumps(comp_doc_tree, indent=4)

        combined_report = build_combined_report(comparison_data)

    # ✅ Final return
    return (
        ref_doc_summary,
        comp_doc_summary,
        extract_short_conclusions(matching_in_docs) if matching_in_docs else "⚠️ Unable to process the response. The JSON structure is invalid or no output was returned by the LLM. Kindly re-run the document comparison.",
        extract_short_conclusions(missing_in_docs) if missing_in_docs else "⚠️ Unable to process the response. The JSON structure is invalid or no output was returned by the LLM. Kindly re-run the document comparison.",
        extract_short_conclusions(contradictions_in_docs) if contradictions_in_docs else "⚠️ Unable to process the response. The JSON structure is invalid or no output was returned by the LLM. Kindly re-run the document comparison.",
        ref_tree_json,
        comp_tree_json,
        combined_report
    )