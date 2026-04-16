import gradio as gr
import fitz  
from services.indexing_docs import process_docs
from services.comparator import comparator
from services.citation import prepare_table

# Gradio UI

with gr.Blocks(title="Policy Document Comparison") as app:

    gr.Markdown("""
    # 📄⬆️ Policy Upload Section
    Compare your company's policy document against a reference policy document,
    identifying matches, gaps and contradictions.
    """)

    # Upload Section
    with gr.Row():
        ref_file = gr.File(
            label="📘 Reference Document",
            file_types=[".pdf"]
        )

        comp_file = gr.File(
            label="📗 Target Document",
            file_types=[".pdf"]
        )
        
    compare_btn = gr.Button("Upload and Run Comparison")

    # Comparison Section

    gr.Markdown("# 📄↔️📄 Document Comparison Section")

    # Sections using Tabs
    with gr.Tabs():

        with gr.Tab("📊 Summary"):
            with gr.Row():
                ref_summary = gr.Textbox(lines=10, label="Reference Document Summary")

                comp_summary = gr.Textbox(lines=10, label="Target Document Summary")

        with gr.Tab("✅ Matches"):
            matches_box = gr.Textbox(lines=10, label="Matching Clauses")

        with gr.Tab("❌ Missing"):
            missing_box = gr.Textbox(lines=10, label="Missing Clauses")

        with gr.Tab("⚠️ Contradictions"):
            contradiction_box = gr.Textbox(lines=10, label="Contradictions")
            
        with gr.Tab("🌳 Document Tree"):
            with gr.Row():
                ref_output = gr.Textbox(lines=10, label="Reference Document Summary")

                comp_output = gr.Textbox(lines=10, label="Company's Document Summary")

    compare_btn.click(
        fn=comparator,
        inputs=[ref_file, comp_file],
        outputs=[ 
            ref_summary,
            comp_summary,
            matches_box,
            missing_box,
            contradiction_box,
            ref_output,
            comp_output,
        ]
    )
    

