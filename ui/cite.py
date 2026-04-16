import gradio as gr
from services.citation import prepare_table

# Citation Section

gr.Markdown("# 🔍 Cite Matching Section")

with gr.Blocks(css="""
    #fixed-table {
        height: 400px;
        overflow-y: auto;
        border: 1px solid #ddd;
    }

    /* 🔥 Kill horizontal scroll from ALL inner wrappers */
    #fixed-table * {
        max-width: 100% !important;
    }

    #fixed-table .wrap,
    #fixed-table > div,
    #fixed-table .table-container {
        overflow-x: hidden !important;
    }

    /* 🔥 Force table to stay inside */
    #fixed-table table {
        table-layout: fixed !important;
        width: 100% !important;
    }

    /* 🔥 Fix column widths */
    #fixed-table th:first-child,
    #fixed-table td:first-child {
        width: 80px !important;
        max-width: 80px !important;
    }

    /* 🔥 Aggressive text wrapping (THIS is the real fix) */
    #fixed-table td,
    #fixed-table th {
        white-space: normal !important;
        word-break: break-all !important;
        overflow-wrap: anywhere !important;
        line-height: 1.4;
    }

    /* 🔥 Prevent expansion */
    #fixed-table td {
        max-width: 0 !important;
    }
    """) as citation:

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
