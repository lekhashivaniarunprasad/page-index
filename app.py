import streamlit as st
from frontend.cite import render_citation_section
from frontend.document_processing import document_upload_process
from frontend.clause_search import clause_search
from frontend.nodes import list_nodes

def app():
    st.set_page_config(layout="wide")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Document Upload and Processing",
        "🔍 Citations",
        "🔖 Clause Search",
        "🗃️ List of all Nodes"
    ])

    with tab1:
        document_upload_process()

    with tab2:
        render_citation_section()
    
    with tab3:
        clause_search()
        
    with tab4:
        list_nodes()