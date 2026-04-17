from ui.layout import app
from ui.cite import citation
from ui.cite_html import citation_html

import gradio as gr

with gr.Blocks() as main_app:
    with gr.Tabs():
        with gr.Tab("Main App"):
            app.render()       
        with gr.Tab("Citation"):
            citation.render()  
        with gr.Tab("Citation HTML"):
            citation_html.render()  

if __name__ == "__main__":
    main_app.launch()
