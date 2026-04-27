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

file_path= None

# Validate JSON structure
def validate_basic_structure(data: dict) -> bool:
    try:
        # Root level check
        required_root = {"reference_document", "target_document", "summaries", "results"}
        if not isinstance(data, dict) or not required_root.issubset(data.keys()):
            return False

        # Results section check
        results = data.get("results", {})
        required_results = {"matches", "missing", "contradictions"}

        if not isinstance(results, dict) or not required_results.issubset(results.keys()):
            return False

        return True

    except Exception:
        return False
    
def extract_node_content(node):
    return (
        node.get("text")
        or node.get("summary")
        or node.get("prefix_summary")
        or node.get("title")
        or ""
    )
    
def flatten_nodes(nodes, visited=None):
    if visited is None:
        visited = set()

    result = {}

    for node in nodes:
        node_id = node.get("node_id")

        if not node_id or node_id in visited:
            continue

        visited.add(node_id)

        result[node_id] = {
            "title": node.get("title"),
            "text": extract_node_content(node),
            "page": node.get("page_index"),
        }

        # 🔁 recurse into children
        children = node.get("nodes", [])
        if isinstance(children, list) and children:
            result.update(flatten_nodes(children, visited))

    return result

def format_citation(node):
    if not isinstance(node, dict):
        return "NOT FOUND"

    title = node.get("title", "")
    text = node.get("text", "")

    if text.startswith(title):
        return text.strip()

    return f"{title}\n{text}".strip()

def clean_text(text):
    return text.replace("\n\n", "\n").strip()

def extract_valid_json_array(raw_data):
    if not isinstance(raw_data, str):
        return []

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
                except:
                    pass

                current_obj = ""
                inside_obj = False

    return objects

def safe_json_load(data):
    if isinstance(data, (list, dict)):
        return data

    if not isinstance(data, str):
        return []

    try:
        return json.loads(data)
    except:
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

def save_all_results(data, custom_name):
    os.makedirs("data_json", exist_ok=True)

    # Clean filename
    clean_name = re.sub(r'[^a-zA-Z0-9_-]', '_', custom_name.strip())
    base_filename = f"{clean_name}.json"
    filepath = os.path.join("data_json", base_filename)

    # ✅ If file exists → append version
    if os.path.exists(filepath):
        name, ext = os.path.splitext(base_filename)
        counter = 1

        while True:
            new_filename = f"{name}_v{counter}{ext}"
            new_filepath = os.path.join("data_json", new_filename)

            if not os.path.exists(new_filepath):
                filepath = new_filepath
                break

            counter += 1

    # Save file
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved: {filepath}")
    return filepath

def extract_short_conclusions(matching_in_docs):

    # Normalize input
    matching_in_docs = safe_json_load(matching_in_docs)

    lines = []

    def get_all_node_lists(node):
        """Collect all possible node reference lists"""
        all_nodes = []

        for key in [
            "list_of_matching_nodes",
            "list_of_missing_nodes",
            "list_of_contradicting_nodes"
        ]:
            value = node.get(key)
            if isinstance(value, list):
                all_nodes.extend(value)

        return list(set(all_nodes))  # remove duplicates

    def process_node(node, level=0):
        if not isinstance(node, dict):
            return

        indent = "  " * level

        node_id = node.get("node_id", "")
        title = node.get("title", "")
        summary = node.get("summary", "")
        conclusion = node.get("short_conclusion", "")

        # ✅ FIXED: get all node lists properly
        mapped_nodes = get_all_node_lists(node)
        mapped_nodes_str = ", ".join(mapped_nodes) if mapped_nodes else ""

        # Build readable block
        block = [
            f"{indent} 📌 Node: [{node_id}] {title}",
            f"{indent * 4}Summary: {summary}..." if summary else "",
            f"{indent * 4}Nodes: {mapped_nodes_str} " if mapped_nodes_str else "",
            f"{indent * 4}Conclusion: {conclusion}" if conclusion else ""
        ]

        lines.append("\n".join([b for b in block if b]))

        # Recurse into children
        for child in node.get("children", []):
            process_node(child, level + 1)

    # Ensure iterable
    if isinstance(matching_in_docs, list):
        for item in matching_in_docs:
            process_node(item)

    return "\n\n".join(lines)

def normalize_pairs(nodes):
    nodes = safe_json_load(nodes)
    normalized_pairs = []

    if not nodes:
        return normalized_pairs

    # ✅ Case 1: ["0001"] → missing target
    if isinstance(nodes, list) and len(nodes) == 1:
        return [[nodes[0], "MISSING"]]

    # ✅ Case 2: ["0000", "0001"]
    if isinstance(nodes, list) and len(nodes) == 2 and not isinstance(nodes[0], (list, tuple)):
        ref_id = nodes[0]
        target_id = nodes[1] if nodes[1] is not None else "MISSING"
        return [[ref_id, target_id]]

    # ✅ Case 3: list of pairs OR mixed values
    if isinstance(nodes, list):
        for item in nodes:

            # Case: ["0000", "0001"]
            if isinstance(item, (list, tuple)) and len(item) >= 2:
                ref_id = item[0]
                target_id = item[1] if item[1] is not None else "MISSING"
                normalized_pairs.append([ref_id, target_id])

            # Case: "0000,0001"
            elif isinstance(item, str):
                parts = item.replace('"', '').split(',')

                if len(parts) == 1:
                    normalized_pairs.append([parts[0].strip(), "MISSING"])

                elif len(parts) >= 2:
                    ref_id = parts[0].strip()
                    target_id = parts[1].strip()
                    target_id = target_id if target_id != "None" else "MISSING"
                    normalized_pairs.append([ref_id, target_id])

    # ✅ Case 4: single string "0001"
    elif isinstance(nodes, str):
        return [[nodes.strip(), "MISSING"]]

    return normalized_pairs

# Function for macthing clauses in document
def print_ref_target_text_matching(file_path):
    rows = []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    matches = safe_json_load(data["results"]["matches"])

    ref_map = flatten_nodes(data["reference_document"]["result"])
    target_map = flatten_nodes(data["target_document"]["result"])

    for match in matches:
        nodes = match.get("list_of_matching_nodes", [])
        normalized_pairs = normalize_pairs(nodes)

        for ref_id, target_id in normalized_pairs:
            ref_node = ref_map.get(ref_id)
            target_node = target_map.get(target_id)

            rows.append({
                "Type": "Match",
                "Reference": clean_text(format_citation(ref_node)),
                "Target": clean_text(format_citation(target_node))
            })

    return rows

def print_ref_target_text_missing(file_path):
    rows = []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    missing = safe_json_load(data["results"]["missing"])
    print("\n\nMissing Nodes:\n\n", missing)

    # Flatten documents
    ref_map = flatten_nodes(data["reference_document"]["result"])
    target_map = flatten_nodes(data["target_document"]["result"])

    print("\n\nReference Map:\n\n", ref_map)
    print("\n\nTarget Map:\n\n", target_map)

    seen = set()  # ✅ avoid duplicates

    for miss in missing:
        parent_id = miss.get("node_id")  # context node
        parent_node = ref_map.get(parent_id)

        node_ids = miss.get("list_of_missing_nodes", [])
        if not isinstance(node_ids, list):
            continue

        for ref_id in node_ids:
            if ref_id in seen:
                continue
            seen.add(ref_id)

            ref_node = ref_map.get(ref_id)

            rows.append({
                "Type": "Missing",
                "Parent": clean_text(format_citation(parent_node)) if parent_node else "",
                "Reference": clean_text(format_citation(ref_node)) if ref_node else f"[Missing Node ID: {ref_id}]",
                "Target": "❌ Not Present"
            })

    print("\n\nMissing rows:\n\n", rows)
    return rows

# Function for Contradicting clauses in document

def print_ref_target_text_contradictions(file_path):
    rows = []

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # ✅ load contradictions safely
    contradictions = safe_json_load(data["results"].get("contradictions", []))
    print("\n\nContradicting :\n\n", contradictions)
    
    # ✅ use same flatten logic
    ref_map = flatten_nodes(data["reference_document"]["result"])
    target_map = flatten_nodes(data["target_document"]["result"])

    for item in contradictions:
        # 🔁 handle possible key variations
        nodes = (
            item.get("list_of_contradicting_nodes")
            or item.get("list_of_matching_nodes")   # fallback if LLM used wrong key
            or []
        )

        normalized_pairs = normalize_pairs(nodes)

        # 🔍 fallback: sometimes LLM gives only node_id
        if not normalized_pairs and item.get("node_id"):
            ref_id = item.get("node_id")
            normalized_pairs = [[ref_id, None]]

        for ref_id, target_id in normalized_pairs:
            ref_node = ref_map.get(ref_id)
            target_node = target_map.get(target_id) if target_id else None

            rows.append({
                "Type": "Contradiction",
                "Reference": clean_text(format_citation(ref_node)),
                "Target": (
                    clean_text(format_citation(target_node))
                    if target_node else "❌ Not Found / Contradicting"
                ),
                "Conclusion": item.get("short_conclusion", "")
            })
    print("\n\nContradicting rows:\n\n", rows)
    return rows
    