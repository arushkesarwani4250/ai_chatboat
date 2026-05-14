from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

import shutil
import os
import fitz

from pydantic import BaseModel

from database import engine, SessionLocal
from models import Base, UploadedFile

from rag import store_text_in_vector_db, ask_question


# ==============================
# CREATE DATABASE TABLES
# ==============================

Base.metadata.create_all(bind=engine)


# ==============================
# FASTAPI APP
# ==============================

app = FastAPI()


# ==============================
# CORS
# ==============================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# UPLOAD FOLDER
# ==============================

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==============================
# CHAT REQUEST MODEL
# ==============================


class ChatRequest(BaseModel):
    question: str


# ==============================
# HOME ROUTE
# ==============================


@app.get("/")
def home():

    return {"message": "RAG Backend Running Successfully"}


# ==============================
# UPLOAD PDF API
# ==============================


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    # Save file path
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(file.file, buffer)

    # Store metadata in SQLite
    db = SessionLocal()

    new_file = UploadedFile(filename=file.filename, filepath=file_path)

    db.add(new_file)

    db.commit()

    # ==============================
    # PDF TEXT EXTRACTION
    # ==============================

    pdf_document = fitz.open(file_path)

    extracted_text = ""

    for page in pdf_document:

        extracted_text += page.get_text()

    pdf_document.close()

    # ==============================
    # STORE EMBEDDINGS IN CHROMADB
    # ==============================

    total_chunks = store_text_in_vector_db(extracted_text)

    return {
        "message": "PDF uploaded successfully",
        "filename": file.filename,
        "chunks_created": total_chunks,
    }


# ==============================
# CHAT API
# ==============================


@app.post("/chat")
async def chat(request: ChatRequest):

    answer = ask_question(request.question)

    return {"question": request.question, "answer": answer}
