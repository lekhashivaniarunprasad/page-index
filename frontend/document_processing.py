import streamlit as st
import fitz, os
from services.indexing_docs import process_docs
from services.comparator import comparator
from services.citation import prepare_table
    
def document_processing(results):
        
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
    