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
            "summary": (n.get("summary") or n.get("text", ""))[:150],
        }

        if n.get("nodes"):
            entry["children"] = compress_node(n["nodes"])

        compressed.append(entry)

    return compressed

def matching_tree(ref_doc_tree, comp_doc_tree):
    client = OpenAI(
            # Loading key
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    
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

            Compare the Target Document against the Reference Document and identify:

            1. MATCHES
            - Clauses or sections that are semantically similar
            - Even if wording differs but meaning is same

            -----------------------

            STRICT INSTRUCTIONS (VERY IMPORTANT):

            - Use ONLY the provided data (no external knowledge)
            - Every finding MUST be grounded in node summaries
            - DO NOT hallucinate or assume missing content
            - If unsure, skip rather than guess

            -----------------------

            OUTPUT FORMAT :
            
            [Ref: <title> | <node_id>] ↔ [Target: <title> | <node_id>]
            Reason: <short explanation>

            -----------------------

            NOTES:

            - Be precise and concise
            - Focus on meaning, not exact wording
            - Ensure traceability via node_id and title
            - If no items exist in a category, return empty list []

            GIVE ANSWER IN POINT NUMBER FOR BETTER READIABILTY  
            """
    response = client.responses.create(
        input=prompt,
        model="openai/gpt-oss-20b",
    )
    print(response.output_text)

    return response.output_text