import os
import json
import pandas as pd
from services.helper import (
    print_ref_target_text_matching,
    print_ref_target_text_missing,
    print_ref_target_text_contradictions,
    safe_json_load
)
file_path = None

def prepare_table(selection, matches, missing, contradictions, file_path):
    rows = []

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
        rows = print_ref_target_text_matching(file_path)
        print(rows)

    # ✅ MISSING
    elif selection == "Missing":
        rows = print_ref_target_text_missing(file_path)

    # ✅ CONTRADICTIONS (FIXED)
    elif selection == "Contradictions":
        rows = print_ref_target_text_contradictions(file_path)

    return rows