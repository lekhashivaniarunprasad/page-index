import gradio as gr
import pandas as pd
import json, os
from services.helper import print_ref_target_text


# ---------- DATA PREP FUNCTION ----------
def prepare_table(selection, matches, missing, contradictions):
    rows = []
    
    # Check if file exists
    file_path = "data_json/comparison.json"
    if os.path.exists(file_path):
        print("Preparing table...")
        with open(file_path, "r", encoding="utf-8") as f:
            comparison_data = json.load(f)
            
        # Trees
        ref_tree = comparison_data["reference_document"]["result"]
        target_tree = comparison_data["target_document"]["result"]

        if selection == "Matches":
            rows = print_ref_target_text()

        elif selection == "Missing":
            # Missing is text → split properly
            print_ref_target_text()
            parts = missing.split("\n\n")
            for p in parts:
                if p.strip():
                    rows.append({
                        "Type": "Missing",
                        "Reference": p,
                        "Target": "—"
                    })

        elif selection == "Contradictions":
            parts = contradictions.split("\n\n")
            for p in parts:
                if p.strip():
                    rows.append({
                        "Type": "Contradiction",
                        "Reference": p,
                        "Target": p
                    })

        return pd.DataFrame(rows)
    else:
        return "File not Found..."

