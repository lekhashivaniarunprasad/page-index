import streamlit as st
from frontend.cite import render_citation_section
from frontend.document_processing import document_upload_process

def app():
    st.set_page_config(layout="wide")

    tab1, tab2 = st.tabs([
        "📄 Document Upload and Processing",
        "🔍 Citations"
    ])

    with tab1:
        document_upload_process()

    with tab2:
        render_citation_section()