from openai import OpenAI, AzureOpenAI
from dotenv import load_dotenv
import json, os

def find_relevant_nodes(tree, query):
    
    # Groq AI CLient Initialization
    client = OpenAI(
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    
    # AZURE GPT4 CLient Initialization
    # endpoint = "https://ashle-mo6ukpeo-eastus2.cognitiveservices.azure.com/"
    # model_name = "gpt-4o"
    # deployment = "gpt-4o"

    # subscription_key = os.getenv("AZURE_API_KEY")
    # api_version = "2024-12-01-preview"

    # client = AzureOpenAI(
    #     api_version=api_version,
    #     azure_endpoint=endpoint,
    #     api_key=subscription_key,
    # )
    
    prompt = f"""
    You are given a query and a document tree.
    ---------------------------------
    
    TASK:

    - Identify the MOST RELEVANT node_ids that answer the query
    - Always return AT LEAST ONE node if any partial relevance exists
    - Do NOT return empty unless absolutely nothing matches
    
    Query:
    {query}

    Tree:
    {json.dumps(tree, indent=2)}
    ----------------------------------
    
    OUTPUT FORMAT:
            
    [
        {{
                "node_id": "<target_node_id>",
                "title": "<target_title>",
                "page": <page_number>,
                "thinking": <Thinking process and reason in short>
        }}
    ]
    
    -----------------------------------
    RULES:

    - Use ONLY the given tree
    - No hallucination
    - If multiple matches exist, return multiple objects
    - If only partial match exists → still include it
    - DO NOT return empty unless completely irrelevant

    RETURN ONLY JSON. NO TEXT.

    """
    # GROQ Chat completion
    response = client.responses.create(
        input=prompt,
        model="openai/gpt-oss-20b",
    )
    print(response.output_text)
    
    return response.output_text

    # # Azure OpenAI
    
    # response = client.chat.completions.create(
    # messages=[
    #     {
    #         "role": "system",
    #         "content": "You are an expert document analyst specializing in regulatory and policy documents.",
    #     },
    #     {
    #         "role": "user",
    #         "content": prompt,
    #     }
    # ],
    # max_tokens=4096,
    # temperature=1.0,
    # top_p=1.0,
    # model=deployment
    # )

    # print(response.choices[0].message.content)
    
    # return response.choices[0].message.content

def get_filtered_nodes(data):
    if isinstance(data, str):
        data = json.loads(data)
    
    if not isinstance(data, list):
        print("Invalid input")
        return

    for item in data:
        node_id = item.get("node_id", "N/A")
        title = item.get("title", "N/A")
        page = item.get("page", "N/A")
        thinking = item.get("thinking", "N/A")

        print(f"Node ID : {node_id}")
        print(f"Title   : {title}")
        print(f"Page    : {page}")
        print(f"Reason  : {thinking}")
        print("-" * 50)
    
    return [
        {
            "Node id": item.get("node_id", "N/A"),
            "Title": item.get("title", "N/A"),
            "Thinking": item.get("thinking", "N/A"),
            "Page Number": item.get("page", "N/A"),
        }
        for item in data
    ]


def generate_grounded_answer(reference_tree, target_tree, query):

    # Groq AI CLient Initialization
    client = OpenAI(
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    
    # # AZURE GPT4 CLient Initialization
    # endpoint = "https://ashle-mo6ukpeo-eastus2.cognitiveservices.azure.com/"
    # model_name = "gpt-4o"
    # deployment = "gpt-4o"

    # subscription_key = os.getenv("AZURE_API_KEY")
    # api_version = "2024-12-01-preview"

    # client = AzureOpenAI(
    #     api_version=api_version,
    #     azure_endpoint=endpoint,
    #     api_key=subscription_key,
    # )

    prompt = f"""
    You are given:
    1. A user query
    2. A Reference Document
    3. A Target Document

    ---------------------------------

    TASK:

    - Answer the query clearly using BOTH documents
    - Keep the answer grounded in the provided content
    - Combine insights from both documents into a single response

    ---------------------------------

    Query:
    {query}

    ---------------------------------

    Reference Document:
    {json.dumps(reference_tree, indent=2)}

    ---------------------------------

    Target Document:
    {json.dumps(target_tree, indent=2)}

    ---------------------------------

    OUTPUT FORMAT (STRICT String):

    ---------------------------------

    RULES:

    - Use ONLY provided documents
    - No hallucination
    - If multiple sections are relevant → include them
    - Keep answer crisp but meaningful
    - Supporting nodes should include most relevant clauses

    RETURN ONLY in String
    """

    # GROQ Chat completion
    response = client.responses.create(
        input=prompt,
        model="openai/gpt-oss-20b",
    )
    print(response.output_text)
    
    return response.output_text

    # # Azure OpenAI
    # deployment = "gpt-4o"
    # response = client.chat.completions.create(
    # messages=[
    #     {
    #         "role": "system",
    #         "content": "You are an expert document analyst specializing in regulatory and policy documents.",
    #     },
    #     {
    #         "role": "user",
    #         "content": prompt,
    #     }
    # ],
    # max_tokens=4096,
    # temperature=1.0,
    # top_p=1.0,
    # model=deployment
    # )

    # print(response.choices[0].message.content)
    
    # return response.choices[0].message.content