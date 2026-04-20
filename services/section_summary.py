from openai import OpenAI
from dotenv import load_dotenv
import os
import json, glob

load_dotenv()

def compress_node(nodes: dict):

    compressed = []
    
    for n in nodes:
        
        if not isinstance(n, dict):
            continue
        
        entry = {
            "node_id": n.get("node_id"),
            "title": n.get("title"),
            "page": n.get("page_index", "?"),
            "summary": (n.get("summary") or n.get("text", ""))[:150],
        }

        # ✅ Handle children properly
        if n.get("nodes"):
            entry["children"] = compress_node(n["nodes"])

        compressed.append(entry)

    return compressed

def summary_tree(tree) :

    client = OpenAI(
            # Loading key
            api_key = os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
        )
    
    nodes = tree.get("result", []) if isinstance(tree, dict) else tree
    
    compressed_tree = compress_node(nodes)

    prompt = f"""You are an expert document analyst specializing in regulatory and policy documents.

                Your task is to generate a concise and accurate summary STRICTLY grounded in the provided document structure.
                Document Tree:
                {json.dumps(tree, indent=2)}
                
                
                INSTRUCTIONS:

                1. Use ONLY the information present in the document.
                - Do NOT add assumptions, interpretations, or external knowledge.
                - Do NOT hallucinate missing details.
                
                2. Be concise:
                - Target length: 120–180 words
                - Avoid repetition

                3. Structure output as:
                - A single coherent paragraph
                - No bullet points
                - No headings

                """
    response = client.responses.create(
        input=prompt,
        model="openai/gpt-oss-20b",
    )
    print(response.output_text)
    return response.output_text
    # client = OpenAI(
    #     base_url="http://localhost:11434/v1",
    #     api_key="ollama"
    # )

    # response = client.chat.completions.create(
    #     model="gemma4",  
    #     messages=[
    #         {"role": "user", "content": prompt}
    #     ],
    #     stream=False   
    # )

    # print(response.choices[0].message.content)

    
    # return response.choices[0].message.content
