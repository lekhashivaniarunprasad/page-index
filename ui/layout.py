import gradio as gr
import fitz  
from services.indexing_docs import process_docs
from services.comparator import comparator

# Gradio UI

with gr.Blocks(title="Policy Document Comparison") as app:

    gr.Markdown("""
    # 📄 Policy Upload Section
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
            label="📗 Company Document",
            file_types=[".pdf"]
        )

    # process_btn = gr.Button("Upload and show Document Tree")

    # # Output Section
    # with gr.Row():
    #     ref_output = gr.Textbox(
    #         label="Reference Document Text",
    #         lines=20
    #     )

    #     comp_output = gr.Textbox(
    #         label="Company Document Text",
    #         lines=20
    #     )

    # # Action
    # process_btn.click(
    #     fn=process_docs,
    #     inputs=[ref_file, comp_file],
    #     outputs=[ref_output, comp_output]
    # )

    # Comparison Section

    gr.Markdown("# 📄 Document Comparison Section")

    # Sections using Tabs
    with gr.Tabs():

        with gr.Tab("📊 Summary"):
            with gr.Row():
                ref_summary = gr.Textbox(lines=10, label="Reference Document Summary")

                comp_summary = gr.Textbox(lines=10, label="Company's Document Summary")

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

    compare_btn = gr.Button("Run Comparison")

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


