import gradio as gr
from services.citation import prepare_table

# Citation Section

gr.Markdown("# 🔍 Cite Matching Section")

with gr.Blocks() as citation:

    gr.Markdown("# 🔍 Cite Matching Section")

    # Radio selection
    selection = gr.Radio(
        choices=["Matches", "Missing", "Contradictions"],
        value="Matches",
        label="Select Comparison Type",
    )

    # Table container (IMPORTANT)
    with gr.Column(elem_id="fixed-table"):
        table = gr.Dataframe(
            headers=["Type", "Reference", "Target"],
            datatype=["str", "str", "str"],
            interactive=False,
            column_widths=[80, "45%", "45%"]
        )

    # Hidden states (simulate backend)
    matches_state = gr.State([])
    missing_state = gr.State("")
    contradictions_state = gr.State("")

    # Update table on change
    selection.change(
        fn=prepare_table,
        inputs=[selection, matches_state, missing_state, contradictions_state],
        outputs=table,
    )
