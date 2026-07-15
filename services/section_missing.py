from openai import OpenAI
from dotenv import load_dotenv
import os
import json, glob

load_dotenv()

def compress_node(nodes: dict):

    compressed = []

    for n in nodes:
        
        if not isinstance(n, dict):
            continue
        
        entry = {
            "node_id": n.get("node_id"),
            "title": n.get("title"),
            "page": n.get("page_index", "?"),
            # "summary": (n.get("summary") or n.get("text", ""))[:150],
            "summary": (n.get("summary") or n.get("text", "")),
        }

        # ✅ Handle children properly
        if n.get("nodes"):
            entry["children"] = compress_node(n["nodes"])

        compressed.append(entry)

    return compressed

def missing_tree(ref_doc_tree, comp_doc_tree, client):
    
    nodes_ref = ref_doc_tree.get("result", []) if isinstance(ref_doc_tree, dict) else tree
    
    compressed_tree_ref = compress_node(nodes_ref)
    
    nodes_comp = comp_doc_tree.get("result", []) if isinstance(comp_doc_tree, dict) else tree
    
    compressed_tree_comp = compress_node(nodes_comp)       

    prompt = f"""
            You are an expert compliance and document comparison analyst.

            You are given two document trees:
            1. Reference Document (Source of truth)
            2. Target Document (To be evaluated)

            Each document contains nodes with:
            - node_id
            - title
            - summary

            -----------------------
            REFERENCE DOCUMENT:
            {json.dumps(compressed_tree_ref, indent=2)}
            -----------------------

            TARGET DOCUMENT:
            {json.dumps(compressed_tree_comp, indent=2)}
            -----------------------

            TASK:

            Identify ALL important clauses present in the Reference Document that are MISSING in the Target Document.

            1. Missing
            - Clauses or sections that are semantically similar
            - Even if wording differs but meaning is same

            -----------------------

            STRICT INSTRUCTIONS:

            - Use ONLY the provided summaries (no external knowledge)
            - A clause is considered MISSING if:
            • No equivalent meaning exists in the target document
            • OR coverage is significantly incomplete

            - Perform SEMANTIC comparison (not keyword matching)
            - Do NOT mark as missing if meaning is already covered elsewhere in target
            - Use list_of_missing_nodes for missing reference node IDs only
            - Do NOT include a target node ID in list_of_missing_nodes
            - Do NOT output the same node ID as both missing reference and target
            - If the clause is missing, set node_id to "MISSING" or to a non-matching target context
            - If unsure → SKIP (do not guess)

            -----------------------

            OUTPUT FORMAT :
            
            [
            {{
                "node_id": "<target_node_id>",
                "title": "<target_title>",
                "page": <page_number>,
                "summary": "<clean summary>",
                "has_children": true/false,
                "short_conclusion": "[Ref: <ref_title> | <ref_node_id>] ↔ [Target: <target_title> | <target_node_id>] Reason: <short explanation>",
                "children": [],
                "list_of_missing_nodes": [ "<ref_node_id>" ]
            }}
            ]

            -----------------------

            NOTES:

            - Be precise and concise
            - Focus on meaning, not exact wording
            - Ensure traceability via node_id and title
            - If no items exist in a category, return empty list []

            GIVE ANSWER SRTICTLY IN JSON in above mentioned format only without variation  
            """
    # GROQ Chat completion
    response = client.responses.create(
        input=prompt,
        model="openai/gpt-oss-20b",
    )
    print(response.output_text)
    
    return response.output_text

    # # Azure OpenAI
    # deployment = "gpt-4o"
    # response = client.chat.completions.create(
    # messages=[
    #     {
    #         "role": "system",
    #         "content": "You are an expert document analyst specializing in regulatory and policy documents.",
    #     },
    #     {
    #         "role": "user",
    #         "content": prompt,
    #     }
    # ],
    # max_tokens=4096,
    # temperature=1.0,
    # top_p=1.0,
    # model=deployment
    # )

    # print(response.choices[0].message.content)
    
    # return response.choices[0].message.content