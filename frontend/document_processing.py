import streamlit as st
import fitz, os
from services.indexing_docs import process_docs
from services.comparator import comparator
from services.citation import prepare_table
    
def document_upload_process():
    
    st.set_page_config(page_title="Policy Document Comparison", layout="wide")
    st.markdown("""
        <style>
        button[data-baseweb="tab"] {
            font-size: 18px !important;
            padding: 10px 20px !important;
            border-radius: 8px !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            font-size: 20px !important;
            background-color: #262730 !important;
        }
        </style>
        """, unsafe_allow_html=True)
    # Title
    st.markdown("""
    ### 📄⬆️ Policy Upload Section
    Compare your company's policy document against a reference policy document,
    identifying matches, gaps and contradictions.
    """)

    # Upload Section
    col1, col2 = st.columns(2)

    with col1:
        ref_file = st.file_uploader("📘 Reference Document", type=["pdf"])

    with col2:
        comp_file = st.file_uploader("📗 Target Document", type=["pdf"])

    compare_btn = st.button("Upload and Run Comparison")

    # Placeholder variables
    results = None

    # Run comparison
    if compare_btn:
        if ref_file is None or comp_file is None:
            st.warning("⚠️ Please upload both documents")
        else:
            with st.spinner("Processing documents..."):
                results = comparator(ref_file, comp_file)
    
    # Display Section
    st.markdown("### 📄↔️📄 Document Comparison Section")

    if results:
        (
            ref_summary,
            comp_summary,
            matches,
            missing,
            contradictions,
            ref_tree,
            comp_tree
        ) = results

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📊 Summary",
            "✅ Matches",
            "❌ Missing",
            "⚠️ Contradictions",
            "🌳 Document Tree"
        ])

        # Summary Tab
        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                st.text_area("Reference Document Summary", ref_summary, height=500)
            with col2:
                st.text_area("Target Document Summary", comp_summary, height=500)

        # Matches
        with tab2:
            st.text_area("Matching Clauses", matches, height=500)

        # Missing
        with tab3:
            st.text_area("Missing Clauses", missing, height=500)

        # Contradictions
        with tab4:
            st.text_area("Contradictions", contradictions, height=500)

        # Tree
        with tab5:
            col1, col2 = st.columns(2)
            with col1:
                st.text_area("Reference Document Tree", ref_tree, height=500)
            with col2:
                st.text_area("Target Document Tree", comp_tree, height=500)
    
        if st.button("🔄 Re-run Comparison"):
            if os.path.exists("data_json/comparison.json"):
                os.remove("data_json/comparison.json")