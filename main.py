from agno.agent import Agent
from agno.models.ollama import Ollama
from agno.knowledge.knowledge import Knowledge
from agno.knowledge.embedder.ollama import OllamaEmbedder
from agno.vectordb.qdrant import Qdrant
from pathlib import Path
from uuid import uuid4
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from agno.vectordb.search import SearchType
from agno.knowledge.reranker.mmr import MMRReranker

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True) 

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

vector_db= Qdrant(
    collection="my_documents_v2",
    path= "./qdrant_local_db",
    search_type= SearchType.hybrid,
    embedder=OllamaEmbedder(
        id="nomic-embed-text",
        dimensions=768,
        host= OLLAMA_HOST
    ),
)


if not vector_db.exists():
    vector_db.create()

knowledge = Knowledge(
    max_results=6,
    vector_db=vector_db,
    reranker=MMRReranker(candidate_multiplier=3),
    )

agent = Agent(
    model=Ollama(
        id="qwen2.5:3b",
        host=OLLAMA_HOST,
    ),
    knowledge=knowledge,
    search_knowledge=False,
    add_knowledge_to_context=True,
    instructions=[
        "You are a helpful document assistant.",
        "Answer from the retrieved documents only.",
        "If the answer is not in the documents, say: 'I cannot find this information in the uploaded documents.'",
        "Clearly state which document each fact came from",
    ],
    markdown=True,
)

# Fastapi

app = FastAPI(
    title=" Multi-Document Hybrid RAG Assistant",
    description="Multi-document Hybrid Rag Assistant using Qdrant, Ollama, Agno",
    version="1.1.0"
)

class QuestionRequest(BaseModel):
    question: str

@app.get("/health")
def health_check():
    return {
        "status":"ok",
        "message":"Document RAG API is running",
    }

@app.post("/upload-document")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith((".pdf",".docx",".txt")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF,DOCX and TXT files are supported."
        )
    
    saved_filename =  f"{uuid4()}_{file.filename}"  # add a unique prefix so same name do not over write each other
    saved_path = UPLOAD_DIR / saved_filename

    # save uploaded file locally
    file_content = await file.read()
    saved_path.write_bytes(file_content)

    try:
        # read doc, split into chunks & store in qdrant
       knowledge.insert(
           name = file.filename,
           path = str(saved_path),
       )

       return {
           "message":"Document uploaded succesfully.",
           "filename": file.filename,
           "saved_path": str(saved_path),
       }
    
    except Exception as e:
        if saved_path.exists():
            saved_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Could not index document: {str(e)}",
        )    
    
@app.delete("/clear-documents")
def clear_documents():
    try:
        vector_db.delete()
        vector_db.create()
        return {"message":"All documents cleared from the knowledge base."}
   
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not clear documents: {str(e)}",
        )    

@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        retrieved_docs= knowledge.search(query=request.question)
        sources = list({doc.name for doc in retrieved_docs[:2] if doc.name})
       
        response = agent.run(request.question)

        return{
            "question": request.question,
            "answer": response.content,
            "sources": sources,
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not proceed question: {str(e)}",
        )
    

