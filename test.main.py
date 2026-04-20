from page_index.page_indexing import PageIndex
from llm.llm_tree_search import PageRetreival
import gradio as gr

def run_app():

    with gr.Blocks(theme=gr.themes.Glass()) as demo:
        ...

def main():

    print("#" * 40 + " Page Index " + "#" * 40 + "\n\n")

    # import PDF and pre-processing
    print(" Extracting data from Raw folder ... ")

    # # LLM indexing
    # sebi_guidlines = PageIndex()
    # sebi_guidlines.load_pdf()
    # doc_id = sebi_guidlines.check_if_doc_exists()
    # if not doc_id:
    #     sebi_guidlines.index_page()
    # sebi_guidlines.get_document_structure(doc_id)

    # LLM Retrieval

    sebi_guidlines_retreival = PageRetreival()
    print(" Retrieving data from LLM tree ... ")
    sebi_guidlines_retreival.load_tree()
    Question = "When intraday borrowings should be used and mention rules specific to mutual funds"
    sebi_guidlines_retreival.llm_tree_search(query=Question)


if __name__ == "__main__":
    main()
