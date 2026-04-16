import gradio as gr
from services.citation import prepare_table


def format_cards(rows):
    html = ""

    for i, row in enumerate(rows, 1):
        html += f"""
        <div style="
            border:1px solid #ddd;
            border-radius:10px;
            padding:14px;
            margin-bottom:12px;
            background:#fafafa;
        ">

            <div style="
                font-weight:bold;
                margin-bottom:10px;
                color:#333;
            ">
                {row["Type"]} {i}
            </div>

            <div style="
                display:flex;
                gap:12px;
            ">

                <!-- Reference -->
                <div style="
                    flex:1;
                    padding:10px;
                    background:#e8f0fe;
                    border-radius:6px;
                ">
                    <div style="font-weight:600; margin-bottom:6px;">
                        Reference
                    </div>
                    <div style="
                        font-size:13px;
                        line-height:1.5;
                        white-space:pre-wrap;
                    ">
                        {row["Reference"]}
                    </div>
                </div>

                <!-- Target -->
                <div style="
                    flex:1;
                    padding:10px;
                    background:#fef3e8;
                    border-radius:6px;
                ">
                    <div style="font-weight:600; margin-bottom:6px;">
                        Target
                    </div>
                    <div style="
                        font-size:13px;
                        line-height:1.5;
                        white-space:pre-wrap;
                    ">
                        {row["Target"]}
                    </div>
                </div>

            </div>

        </div>
        """

    return html


with gr.Blocks() as app:

    gr.Markdown("# 🔍 Cite Matching Section")

    btn = gr.Button("Load Matches")

    output = gr.HTML(elem_id="scroll-box")
