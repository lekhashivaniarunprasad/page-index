import os
import json
import pandas as pd
from services.helper import (
    print_ref_target_text_matching,
    print_ref_target_text_missing,
    safe_json_load
)

def prepare_table(selection, matches, missing, contradictions):
    rows = []

    file_path = "data_json/comparison.json"

    # ❌ File not found → return empty list (NOT string)
    if not os.path.exists(file_path):
        return []

    print("Preparing table...")

    # Load data
    with open(file_path, "r", encoding="utf-8") as f:
        comparison_data = json.load(f)
    #print(comparison_data)
    # ✅ MATCHES
    if selection == "Matches":
        rows = print_ref_target_text_matching()
        print(rows)

    # ✅ MISSING
    elif selection == "Missing":
        rows = print_ref_target_text_missing()

    # ✅ CONTRADICTIONS (FIXED)
    elif selection == "Contradictions":

        contradictions = safe_json_load(
            comparison_data["results"]["contradictions"]
        )

        for item in contradictions:
            if isinstance(item, dict):
                rows.append({
                    "Type": "Contradiction",
                    "Reference": item.get("reference_text", ""),
                    "Target": item.get("target_text", "")
                })
            else:
                # fallback (in case of bad structure)
                rows.append({
                    "Type": "Contradiction",
                    "Reference": str(item),
                    "Target": ""
                })

    return rows