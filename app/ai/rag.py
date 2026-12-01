import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.ai.prompts import SYSTEM_PROMPT
from app.knowledge.load_documents import build_vector_store

load_dotenv()

if os.path.exists("/home"):
    CHROMA_DIR = "/home/chroma_db"
else:
    CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")

# Check if database exists and has data. If not, build it automatically!
vectorstore = None
if os.path.exists(CHROMA_DIR) and os.listdir(CHROMA_DIR):
    try:
        vectorstore = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)
        # Check if collection is actually empty
        if vectorstore._collection.count() == 0:
            raise ValueError("Database is empty")
    except Exception as e:
        print(f"Error loading DB: {e}. Rebuilding...")
        vectorstore = build_vector_store()
else:
    print("Database not found. Building new database...")
    vectorstore = build_vector_store()

# Model configuration (using the stable model)
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

def ask_museum(question: str, object_id: str | None = None):
    if not vectorstore:
        return "Database failed to load.", []

    # Fix case sensitivity from Unity
    if object_id:
        object_id = object_id.strip().upper() 
        retriever = vectorstore.as_retriever(
            search_kwargs={"k": 4, "filter": {"object_id": object_id}}
        )
    else:
        retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    docs = retriever.invoke(question)
    context = "\n\n".join([d.page_content for d in docs])

    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke({"context": context, "question": question})
    sources = list(set([d.metadata.get("source", "unknown") for d in docs]))
    return answer, sources