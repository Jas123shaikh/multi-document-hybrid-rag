# Multi-Document Hybrid RAG Assistant

A document Q&A app built with RAG that lets you upload PDF,DOCX,and TXT files and ask questions about them with source citations.

Live Demo: [View on Hugging Face Spaces](https://huggingface.co/spaces/Jasmineshk/multi-document-hybrid-rag)

## Key Features
- Upload and chat with `.pdf`, `.docx`, and `.txt` documents.
- Uses hybrid search in Qdrant combining `nomic-embed-text` embeddings with `Qdrant/bm25` Qdrant search.
- Reranks search results using `MMR` (Maximal Marginal Relevance) to avoid duplicate chunks.
- Shows exact source file names for every answer and refuses questions outside the uploaded context.
- Includes an evaluation script `evaluate.py` using Agno's `AccuracyEval` (scored 10/10 on resume entity extraction).

## Tech Stack
- Framework & Eval: Agno
- LLM & Embeddings: Ollama (`qwen2.5:3b` & `nomic-embed-text`)
- Vector Database: Qdrant 
- Backend & UI: FastAPI, Streamlit, Docker

## How to Run Locally

1. Clone the repository and create a virtual environment:
   ```bash
   git clone https://github.com
   cd multi-document-hybrid-rag
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

3. Make sure Ollama is running with the required models:
   ```bash
   ollama pull nomic-embed-text
   ollama pull qwen2.5:3b
   ```

4. Start Qdrant using Docker:
   ```bash
   docker start qdrant
   # (Or if running for the first time: docker run -d --name qdrant -p 6333:6333 qdrant/qdrant)
   ```

5. Start the FastAPI backend (Terminal 1):
   ```bash
   python -m uvicorn main:app --reload 
   ```

6. Start the Streamlit app (Terminal 2):
   ```bash
   streamlit run app.py
   ```

## Note
This project runs 100% locally using Ollama and Qdrant—no paid API keys or `.env` file is needed.




