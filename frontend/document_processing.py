import streamlit as st
import fitz, os
import json
from services.indexing_docs import process_docs
from services.comparator import comparator
from services.citation import prepare_table

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    Document = None
    DOCX_AVAILABLE = False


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
            comp_tree,
            combined_report
        ) = results

        st.markdown("### 📄 Combined Comparison Report")

        # Render as Markdown for better readability
        st.markdown(combined_report, unsafe_allow_html=False)

        with st.expander("View raw document tree data"):
            col1, col2 = st.columns(2)
            with col1:
                st.text_area("Reference Document Tree", ref_tree, height=400)
            with col2:
                st.text_area("Target Document Tree", comp_tree, height=400)

        # Bottom: offer DOCX download if library is available
        from io import BytesIO

        def make_docx(md_text):
            if not DOCX_AVAILABLE:
                return None
            doc = Document()
            for line in md_text.splitlines():
                if line.startswith('# '):
                    doc.add_heading(line.lstrip('# ').strip(), level=1)
                elif line.startswith('## '):
                    doc.add_heading(line.lstrip('# ').strip(), level=2)
                elif line.startswith('### '):
                    doc.add_heading(line.lstrip('# ').strip(), level=3)
                elif line.startswith('> '):
                    doc.add_paragraph(line.lstrip('> ').strip())
                else:
                    doc.add_paragraph(line)
            bio = BytesIO()
            doc.save(bio)
            bio.seek(0)
            return bio.read()

        st.markdown("---")
        docx_bytes = make_docx(combined_report)
        if docx_bytes:
            st.download_button("Download report as .docx", data=docx_bytes, file_name="comparison_report.docx")
        else:
            st.info("Install `python-docx` to enable .docx downloads")
    