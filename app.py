import streamlit as st
from frontend.cite import render_citation_section
from frontend.document_processing import document_processing
from frontend.clause_search import clause_search
from frontend.nodes import list_nodes
import fitz, os
from services.indexing_docs import process_docs
from services.comparator import comparator
from services.citation import prepare_table
from services.helper import save_all_results



def app():
    file_path = None
    if "file_path" not in st.session_state:
        st.session_state.file_path = None

    if "results" not in st.session_state:
        st.session_state.results = None
        
    st.set_page_config(layout="wide")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📄 Document Upload and Processing",
        "📄↔️📄 Document Comparison Section",
        "🔖 Clause Search",
        "🔍 Citations",
        "🗃️ List of all Nodes"
    ])

    with tab1:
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

        # Placeholder variables
        results = None

        # Loading files under directory
        
        DIRECTORY = "data_json"
        files = [
            f for f in os.listdir(DIRECTORY)
            if os.path.isfile(os.path.join(DIRECTORY, f))
            and f.lower().endswith(".json")
            and not f.lower().endswith("_combined.json")
        ]
        
        # Sort by the time of creation
        files = sorted(
            files,
            key=lambda f: os.path.getctime(os.path.join(DIRECTORY, f)),
            reverse=True
        )
        
        # ------------------ MODE SELECTION ------------------
        mode = st.radio("Select Mode", ["Upload Documents", "Use Existing File"])

        # Input for custom name (used only in upload mode)
        file_name_input = st.text_input(
            "Save as (comparison name)",
            placeholder="e.g. policy_comparison_v1"
            )

        # Initialize variables
        ref_file, comp_file = None, None
        selected_file = None

        # ------------------ MODE 1: Upload ------------------
        if mode == "Upload Documents":
            ref_file = st.file_uploader("Upload Reference Document", type=["pdf", "docx"])
            comp_file = st.file_uploader("Upload Comparison Document", type=["pdf", "docx"])

        # ------------------ MODE 2: Existing File ------------------
        elif mode == "Use Existing File":
            selected_file = st.selectbox("Select a file", files)

        # ------------------ Disable Logic ------------------
        if mode == "Upload Documents":
            disable_compare = (
                not file_name_input.strip() or 
                ref_file is None or 
                comp_file is None
            )
        else:
            # No restriction for existing file mode
            disable_compare = False

        # ------------------ BUTTON ------------------
        compare_btn = st.button(
            "Run Comparison",
            disabled=disable_compare
        )

        # ------------------ ACTION HANDLING ------------------

        # Upload Mode Execution
        if mode == "Upload Documents" and compare_btn:
            with st.spinner("Processing documents..."):
                results = comparator(
                    ref_doc=ref_file,
                    comp_doc=comp_file,
                    custom_name=file_name_input
                )
                st.session_state.results = results
                st.success(f"✅ Saved: {file_name_input}")
                st.info(f'Kindly click on "Use Existing File" Tab and select {file_name_input}')
        # Existing File Mode Execution
        elif mode == "Use Existing File" and compare_btn:
            if not selected_file:
                st.warning("⚠️ Please select a file.")
            else:
                file_path = os.path.join(DIRECTORY, selected_file)
                st.write(f"Successfully loaded file: {file_path}")

                with st.spinner("Processing file..."):
                    results = comparator(file_path=file_path)
                    st.session_state.file_path = file_path
                    st.session_state.results = results

    with tab2:
        if st.session_state.results:
                document_processing(st.session_state.results)
        else:
            st.info("Run comparison first")
        
    with tab3:
        if st.session_state.file_path:
            clause_search(st.session_state.file_path)
        else:
            st.info("Run comparison first")
    
    with tab4:
        if st.session_state.file_path:
            render_citation_section(st.session_state.file_path)
        else:
            st.info("Run comparison first")
        
    with tab5:
        if st.session_state.file_path:
            list_nodes(st.session_state.file_path)
        else:
            st.info("Run comparison first")

if __name__ == "__main__":
    app()
        