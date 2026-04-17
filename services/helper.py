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

def clean_llm_output(text):
    # remove ```json or ```
    text = re.sub(r"```json|```", "", text).strip()
    return text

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

def normalize_pairs(nodes):
    import json

    if isinstance(nodes, str):
        try:
            nodes = json.loads(nodes)
        except:
            return []

    normalized_pairs = []

    if isinstance(nodes, list):
        if len(nodes) == 2 and all(isinstance(x, str) for x in nodes):
            normalized_pairs.append(nodes)
        else:
            for item in nodes:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    normalized_pairs.append([item[0], item[1]])

    return normalized_pairs

def print_ref_target_text_matching(json_path="data_json/comparison.json"):
    
    rows = []
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    matches = json.loads(data["results"]["matches"])

    ref_map = {
        node["node_id"]: node.get("text", "")
        for node in data["reference_document"]["result"]
    }
    
    target_map = {
        item["node_id"]: item.get("text", "")
        for item in data["target_document"]["result"]
    }
    
    for match in matches:
        nodes = match.get("list_of_matching_nodes", [])

        # 🔥 STEP 1: Handle string case (very important)
        if isinstance(nodes, str):
            try:
                nodes = json.loads(nodes)
            except:
                nodes = []

        # 🔥 STEP 2: Normalize into list of pairs
        normalized_pairs = []

        if isinstance(nodes, list):
            if len(nodes) == 2 and all(isinstance(x, str) for x in nodes):
                normalized_pairs.append(nodes)

            else:
                for item in nodes:
                    if isinstance(item, (list, tuple)) and len(item) >= 2:
                        normalized_pairs.append([item[0], item[1]])

        # 🔥 STEP 3: Build rows safely
        for ref_id, target_id in normalized_pairs:
            ref_text = ref_map.get(ref_id, "NOT FOUND")
            target_text = target_map.get(target_id, "NOT FOUND")

            rows.append({
                "Type": "Match",
                "Reference": ref_text,
                "Target": target_text
            })
    # print("\nMatching Nodes\n", rows)
    return rows

def print_ref_target_text_missing(json_path="data_json/comparison.json"):
    rows = []

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    missing = json.loads(data["results"]["missing"])

    ref_map = {
        node["node_id"]: node.get("text", "")
        for node in data["reference_document"]["result"]
    }

    target_map = {
        item["node_id"]: item.get("text", "")
        for item in data["target_document"]["result"]
    }

    for miss in missing:
        nodes = miss.get("list_of_missing_nodes", [])  

        normalized_pairs = normalize_pairs(nodes)

        for ref_id, target_id in normalized_pairs:
            rows.append({
                "Type": "Missing",
                "Reference": ref_map.get(ref_id, "NOT FOUND"),
                "Target": target_map.get(target_id, "NOT FOUND")
            })
    # print("\nMissing Nodes\n", rows)
    return rows



    