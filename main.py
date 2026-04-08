from page_index.page_indexing import PageIndex

def main():

    print("#"*40 +" Page Index "+ "#"*40 + "\n\n" )

    # import PDF and pre-processing
    print(" Extracting data from Raw folder ... ")
    
    sebi_guidlines = PageIndex()
    sebi_guidlines.load_pdf()
    doc_id = sebi_guidlines.check_if_doc_exists()
    if not doc_id:
        sebi_guidlines.index_page()
    sebi_guidlines.get_document_structure(doc_id)




if __name__ == "__main__":
    main()