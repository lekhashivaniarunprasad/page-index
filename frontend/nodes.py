import streamlit as st
import pandas as pd
import json
import ast

def flatten_doc(nodes, parent_id=None, level=0):
    rows = []

    for node in nodes:
        row = {
            "node_id": node.get("node_id"),
            "title": node.get("title"),
            "page": node.get("page_index"),
            "summary": node.get("summary"),
            "text": node.get("text"),

            # ✅ extra useful fields for tree handling
            "parent_id": parent_id,
            "level": level
        }
        rows.append(row)

        # ✅ handle nested structures (different possible keys)
        children = (
            node.get("nodes") or
            node.get("children") or
            node.get("sub_nodes") or
            []
        )

        if isinstance(children, list) and children:
            rows.extend(
                flatten_doc(
                    children,
                    parent_id=node.get("node_id"),
                    level=level + 1
                )
            )

    return rows


def merge_target_with_results(target_nodes, result_map):
    rows = []

    for node in target_nodes:
        node_id = node.get("node_id")
        result = result_map.get(node_id, {})

        rows.append({
            "node_id": node_id,
            "title": node.get("title"),
            "page": node.get("page_index"),
            "summary": node.get("summary"),
            "text": node.get("text"),  # ✅ ADD THIS

            "result_type": result.get("type", "—"),
            "result_summary": result.get("summary", "—"),
            "conclusion": result.get("conclusion", "—")
        })

    return rows

def clean_text(text, limit=300):
    if not text:
        return ""
    text = text.replace("\n", " ")
    return text[:limit] + "..." if len(text) > limit else text


# -----------------------------
# Main Results UI
# -----------------------------
def list_nodes():
    st.title("📊 Document Comparison Results")

    json_path = "data_json/comparison.json"

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        results = data.get("results", {})

         # -------------------------------
        # 🔘 Radio View (ONLY 2 TABLES)
        # -------------------------------
        view = st.radio(
            "Select View",
            ["Reference Document", "Target"],
            horizontal=True
        )

        # -------------------------------
        # 📄 Reference Document Table
        # -------------------------------
        if view == "Reference Document":
            ref_nodes = data["reference_document"]["result"]
            df_ref = pd.DataFrame(flatten_doc(ref_nodes))

            df_ref["text_preview"] = df_ref["text"].apply(clean_text)

            st.subheader("📄 Reference Document")
            st.dataframe(
                df_ref[["node_id", "title", "page", "summary", "text_preview"]],
                use_container_width=True,
                height=300
            )

            # 🔍 Full Text Viewer
            selected = st.selectbox("View Full Text", df_ref["node_id"])
            if selected:
                row = df_ref[df_ref["node_id"] == selected].iloc[0]
                st.markdown("### 📖 Full Clause Text")
                st.text_area("", row["text"], height=500)

        # -------------------------------
        # 📊 Target + Results Table
        # -------------------------------
        else:
            target_nodes = data["target_document"]["result"]
            df_target = pd.DataFrame(flatten_doc(target_nodes))

            df_target["text_preview"] = df_target["text"].apply(clean_text)

            st.subheader("📄 Target Document")
            st.dataframe(
                df_target[["node_id", "title", "page", "summary", "text_preview"]],
                use_container_width=True,
                height=300
            )

            # 🔍 Full Text Viewer
            selected = st.selectbox("View Full Text", df_target["node_id"])
            if selected:
                row = df_target[df_target["node_id"] == selected].iloc[0]
                st.markdown("### 📖 Full Clause Text")
                st.text_area("", row["text"], height=500)
                
    except Exception as e:
        st.error(f"Error loading file: {e}")