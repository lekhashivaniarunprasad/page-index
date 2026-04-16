from services.section_summary import summary_tree
from services.indexing_docs import process_docs_test
from services.section_matches import matching_tree
from services.section_missing import missing_tree
from services.section_contradiction import contradictions_tree
from pathlib import Path
import json
import os
from datetime import datetime
import uuid
import re


def save_all_results(data):
    os.makedirs("data_json", exist_ok=True)
    
    # Unique ID for production deployment
    
    # run_id = str(uuid.uuid4())[:8]
    # timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    # filename = f"comparison_{timestamp}_{run_id}.json"
    filename = f"comparison.json"
    filepath = os.path.join("data_json", filename)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved: {filepath}")

    return filepath

def extract_short_conclusions(matching_in_docs):
    
    if isinstance(matching_in_docs, str):
        matching_in_docs = json.loads(matching_in_docs)

    short_conclusions = [
        item.get("short_conclusion", "")
        for item in matching_in_docs
    ]
    
    return "\n\n".join(short_conclusions)

def print_ref_target_text(json_path="data_json/comparison.json"):
    
    rows = []
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # ✅ STEP 1: Parse matches (string → JSON)
    matches = json.loads(data["results"]["matches"])

    # ✅ STEP 2: Build reference lookup
    ref_map = {
        node["node_id"]: node.get("text", "")
        for node in data["reference_document"]["result"]
    }

    # ✅ STEP 3: Build target lookup (nested structure)
    target_map = {}
    for item in data["target_document"]["result"]:
        for node in item.get("nodes", []):
            target_map[node["node_id"]] = node.get("text", "")

    # ✅ STEP 4: Print matched texts
    for match in matches:
        for ref_id, target_id in match.get("list_of_matching_nodes", []):

            ref_text = ref_map.get(ref_id, "NOT FOUND")
            target_text = target_map.get(target_id, "NOT FOUND")

            rows.append({
                "Type": "Match",
                "Reference": ref_text,
                "Target": target_text
            })

    return rows



    