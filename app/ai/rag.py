import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.ai.prompts import SYSTEM_PROMPT

load_dotenv()

CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")

embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
vectorstore = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0.3,
    request_timeout=30,
    retries=1,
)

def ask_museum(question: str, object_id: str | None = None):
    print(f"--> 1. Received question: {question}")
    
    if object_id:
        retriever = vectorstore.as_retriever(
            search_kwargs={"k": 4, "filter": {"object_id": object_id}}
        )
    else:
        retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    docs = retriever.invoke(question)
    print(f"--> 2. Found {len(docs)} documents in ChromaDB")
    
    context = "\n\n".join([d.page_content for d in docs])

    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)
    chain = prompt | llm | StrOutputParser()

    print("--> 3. Sending to Gemini... Waiting for response.")
    answer = chain.invoke({"context": context, "question": question})
    
    print("--> 4. Got answer from Gemini!")
    sources = list(set([d.metadata.get("source", "unknown") for d in docs]))
    return answer, sources