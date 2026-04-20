import gradio as gr
from services.citation import prepare_table

custom_css = """
/* Main container */
#fixed-table {
    max-width: 100%;
    overflow-x: hidden !important;
}

/* Force dataframe to take full width */
#fixed-table .gr-dataframe {
    width: 100% !important;
}

/* Table styling */
#fixed-table table {
    table-layout: fixed !important;
    width: 100% !important;
    border-collapse: collapse;
}

/* Cell styling */
#fixed-table td {
    white-space: normal !important;   /* allow wrapping */
    word-wrap: break-word !important;
    overflow-wrap: break-word !important;
    vertical-align: top;
    padding: 8px;
}

/* Header styling */
#fixed-table th {
    white-space: normal !important;
    text-align: left;
    padding: 8px;
}

/* Remove horizontal scrollbar */
#fixed-table .wrap {
    overflow-x: hidden !important;
}
"""

with gr.Blocks(css=custom_css) as citation_html:

    gr.Markdown("# 🔍 Cite Matching Section")

    selection = gr.Radio(
        choices=["Matches", "Missing", "Contradictions"],
        value="Matches",
        label="Select Comparison Type",
    )

    with gr.Column(elem_id="fixed-table"):
        table = gr.Dataframe(
            headers=["Type", "Reference", "Target"],
            datatype=["str", "str", "str"],
            interactive=False,
            column_widths=[80, None, None]  # IMPORTANT: avoid % here
        )

    matches_state = gr.State([])
    missing_state = gr.State("")
    contradictions_state = gr.State("")

    selection.change(
        fn=prepare_table,
        inputs=[selection, matches_state, missing_state, contradictions_state],
        outputs=table,
    )