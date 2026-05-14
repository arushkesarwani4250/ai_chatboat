from dotenv import load_dotenv

load_dotenv()

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_huggingface import HuggingFaceEmbeddings

from langchain_community.vectorstores import Chroma

# from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq

# =========================
# EMBEDDING MODEL
# =========================

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


# =========================
# VECTOR DATABASE
# =========================

vector_db = Chroma(persist_directory="./chroma_db", embedding_function=embedding_model)


# =========================
# OPENAI CHAT MODEL
# =========================

# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)


# =========================
# STORE TEXT
# =========================


def store_text_in_vector_db(text):

    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

    chunks = splitter.split_text(text)

    vector_db.add_texts(chunks)

    return len(chunks)


# =========================
# ASK QUESTION
# =========================


def ask_question(question):

    # Retriever
    retriever = vector_db.as_retriever(search_kwargs={"k": 3})

    docs = retriever.invoke(question)

    # Combine retrieved chunks
    context = "\n\n".join([doc.page_content for doc in docs])

    # Prompt
    prompt = f"""
    Answer the question using ONLY the context below.

    Context:
    {context}

    Question:
    {question}
    """

    # GPT Response
    response = llm.invoke(prompt)

    return response.content
