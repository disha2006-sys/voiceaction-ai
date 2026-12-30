
import os
import json
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

PDF_PATH = "company_policy.pdf"
DB_PATH = "policy_data.json"


def create_policy_database():

    print("Reading PDF...")

    loader = PyPDFLoader(PDF_PATH)
    documents = loader.load()

    print("Splitting PDF...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    data = []

    for chunk in chunks:
        data.append(chunk.page_content)

    with open(DB_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print("Policy Database Created Successfully!")


def ask_policy(question):

    with open(DB_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    from ai_service import generate_ai_response

    context = "\n".join(data)

    prompt = f"""
    Answer using only this company policy.

    Policy:
    {context}

    Question: {question}

    If answer is not available, say:
    Information not found in company policy.
    """

    return generate_ai_response(prompt)
