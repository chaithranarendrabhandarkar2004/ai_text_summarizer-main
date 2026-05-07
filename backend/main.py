from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from transformers import pipeline
from pdfminer.high_level import extract_text
import shutil
import os
import uuid

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

summarizer = pipeline(
    "summarization",
    model="sshleifer/distilbart-cnn-12-6",
    framework="pt"
)

def summarize_large_text(text: str, summarizer):
    words = text.split()
    if len(words) < 10:
        return text

    chunk_size = 400
    chunks = [' '.join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    
    summaries = []
    for chunk in chunks:
        chunk_words = len(chunk.split())
        if chunk_words < 10:
            summaries.append(chunk)
            continue
            
        max_len = min(130, max(30, int(chunk_words * 0.6)))
        min_len = min(30, max(10, int(chunk_words * 0.2)))
        
        try:
            summary = summarizer(chunk, max_length=max_len, min_length=min_len, do_sample=False)
            summaries.append(summary[0]["summary_text"])
        except Exception:
            continue
            
    return " ".join(summaries)


@app.post("/summarize-text/")
async def summarize_text(text: str = Form(...)):
    cleaned_text = " ".join(text.split())
    if len(cleaned_text.split()) < 10:
        return {"summary": "Text is too short to summarize. Please provide more text."}
        
    final_summary = summarize_large_text(cleaned_text, summarizer)
    return {"summary": final_summary}


@app.post("/summarize-pdf/")
async def summarize_pdf(file: UploadFile = File(...)):
    file_path = f"temp_{uuid.uuid4()}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    extracted_text = extract_text(file_path)

    os.remove(file_path)
    
    cleaned_text = " ".join(extracted_text.split())

    if not cleaned_text:
        return {"summary": "No readable text found in PDF"}

    if len(cleaned_text.split()) < 10:
        return {"summary": "Extracted text is too short to summarize."}
        
    final_summary = summarize_large_text(cleaned_text, summarizer)
    return {"summary": final_summary}