import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "museum")

# Azure App Service provides a writable directory at /home/
if os.path.exists("/home"):
    CHROMA_DIR = "/home/chroma_db"
else:
    CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")

def build_vector_store():
    documents = []
    if not os.path.exists(DATA_DIR):
        print(f"Error: Data directory {DATA_DIR} not found!")
        return None

    for filename in os.listdir(DATA_DIR):
        if filename.endswith(".txt"):
            filepath = os.path.join(DATA_DIR, filename)
            loader = TextLoader(filepath, encoding="utf-8")
            docs = loader.load()
            
            # Extract object_id from filename (e.g., object_01.txt -> OBJECT_01)
            object_id = filename.replace(".txt", "").replace("object_", "OBJECT_").upper()
            for doc in docs:
                doc.metadata["object_id"] = object_id
                doc.metadata["source"] = filename
            documents.extend(docs)

    if not documents:
        print("No .txt files found in data directory!")
        return None

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = text_splitter.split_documents(documents)

    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR
    )
    print(f"Knowledge base built successfully at {CHROMA_DIR}. {len(chunks)} chunks stored.")
    return vectorstore

if __name__ == "__main__":
    build_vector_store()