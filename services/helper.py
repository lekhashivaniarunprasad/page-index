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
import tempfile

def extract_valid_json_array(raw_data):
    """
    Handles:
    - string (possibly truncated JSON)
    - already parsed list
    """

    # ✅ Case 1: Already parsed → just return
    if isinstance(raw_data, list):
        return raw_data

    # ❌ Case 2: Not a string → invalid
    if not isinstance(raw_data, str):
        return []

    # ✅ Case 3: String → extract valid JSON objects
    start = raw_data.find("[")
    if start == -1:
        return []

    objects = []
    brace_count = 0
    current_obj = ""
    inside_obj = False

    for char in raw_data[start:]:
        if char == "{":
            brace_count += 1
            inside_obj = True

        if inside_obj:
            current_obj += char

        if char == "}":
            brace_count -= 1

            if brace_count == 0:
                try:
                    obj = json.loads(current_obj)
                    objects.append(obj)
                except json.JSONDecodeError:
                    pass

                current_obj = ""
                inside_obj = False

    return objects

def safe_json_load(data):
    """
    Safely handle:
    - string JSON
    - already parsed list/dict
    - broken/truncated JSON
    """
    
    # ✅ Already parsed
    if isinstance(data, (list, dict)):
        return data

    # ❌ Not string → invalid
    if not isinstance(data, str):
        return []

    # ✅ Try normal parsing
    try:
        return json.loads(data)
    except json.JSONDecodeError:
        # fallback to partial extraction
        return extract_valid_json_array(data)
    
def save_uploaded_file(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(uploaded_file.read())
        return tmp.name
    
def clean_llm_output(data):
    # Case 1: If it's a dictionary
    if isinstance(data, dict):
        return {k: clean_llm_output(v) for k, v in data.items()}

    # Case 2: If it's a list
    elif isinstance(data, list):
        return [clean_llm_output(item) for item in data]

    # Case 3: If it's a string (apply regex)
    elif isinstance(data, str):
        text = re.sub(r"```json|```|^#+\s*", "", data, flags=re.MULTILINE).strip()
        return text

    # Case 4: Other types (int, None, etc.)
    return data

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
    
    # ✅ ALWAYS normalize
    matching_in_docs = safe_json_load(matching_in_docs)

    short_conclusions = [
        item.get("short_conclusion", "")
        for item in matching_in_docs if isinstance(item, dict)
    ]
    
    return "\n\n".join(short_conclusions)

def normalize_pairs(nodes):
    nodes = safe_json_load(nodes)

    normalized_pairs = []

    # ✅ Case 1: ['0003', '0001']
    if isinstance(nodes, list) and len(nodes) == 2 and all(isinstance(x, str) for x in nodes):
        normalized_pairs.append([nodes[0], nodes[1]])
        return normalized_pairs

    # ✅ Case 2: [['0003','0001'], ...]
    if isinstance(nodes, list):
        for item in nodes:
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                normalized_pairs.append([item[0], item[1]])

            # ✅ Case 3: '"0003","0001"'
            elif isinstance(item, str):
                parts = item.replace('"', '').split(',')
                if len(parts) >= 2:
                    normalized_pairs.append([parts[0], parts[1]])

    return normalized_pairs

def print_ref_target_text_matching(json_path="data_json/comparison.json"):
    
    rows = []
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # ✅ FIX
    matches = safe_json_load(data["results"]["matches"])

    ref_map = {
        node["node_id"]: node.get("text", "")
        for node in data["reference_document"]["result"]
    }
    
    target_map = {
        item["node_id"]: item.get("text", "")
        for item in data["target_document"]["result"]
    }
    print(matches)
    for match in matches:
        nodes = match.get("list_of_matching_nodes", [])

        # ✅ normalize safely
        normalized_pairs = normalize_pairs(nodes)
        print(normalized_pairs)
        for ref_id, target_id in normalized_pairs:
            rows.append({
                "Type": "Match",
                "Reference": ref_map.get(ref_id, "NOT FOUND"),
                "Target": target_map.get(target_id, "NOT FOUND")
            })
    # print(rows)
    return rows

def print_ref_target_text_missing(json_path="data_json/comparison.json"):
    
    rows = []

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # ✅ FIX
    missing = safe_json_load(data["results"]["missing"])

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

    return rows

    