import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import pandas as pd
from services.citation import prepare_table
import json, os
from services.helper import flatten_nodes
from services.clause_match import find_relevant_nodes, get_filtered_nodes, generate_grounded_answer

def clause_search():
    st.title("📄 Clause Comparison Assistant")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    json_path="data_json/comparison.json"
    rows = []

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    client = OpenAI(
        # Loading key
        api_key = os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
    )   
            
    ref_map = flatten_nodes(data["reference_document"]["result"])
    # print(json.dumps(ref_map, indent=4))
    target_map = flatten_nodes(data["target_document"]["result"])  
    # print(json.dumps(target_map, indent=4))  

    query = st.text_input("Ask your question about the document:")

    if query:
        st.session_state.chat_history.append(("user", query))
        
        with st.spinner("🔍 Finding relevant clauses..."):
            ref_nodes = find_relevant_nodes(ref_map, query)
            # print(json.dumps(ref_nodes, indent=4))
            target_nodes = find_relevant_nodes(target_map, query)
            # print(json.dumps(target_nodes, indent=4))

        st.write("### 🧠 Reasoning ")
        response = generate_grounded_answer(ref_map, target_map, query)
        st.write(response)
        
        st.write("### 📌 Relevant Sections (Reference)")
        ref_response = get_filtered_nodes(ref_nodes)
        ref_df = pd.DataFrame(ref_response)
        st.dataframe(ref_df)

        st.write("### 📌 Relevant Sections (Target)")
        target_response = get_filtered_nodes(target_nodes)
        target_df = pd.DataFrame(target_response)
        st.dataframe(target_df)