# PDF Analyser

AI-powered PDF question-answering system using **RAG (Retrieval-Augmented Generation)**.  
Upload a PDF and ask natural-language questions — get answers with source citations.

Built with a **FastAPI** backend and **React** frontend in a **neobrutalism** design theme.
The backend does **not** download or run ML models locally. It extracts PDF text locally and sends the selected context to the **Hugging Face Inference API**.
It uses Hugging Face's router endpoint with hosted instruct models that work with the free hosted path and keep latency reasonable.

---

## Project Structure

```
PDF-Analyser/
├── backend/
│   ├── app/
│   │   ├── __init__.py       # Package init
│   │   ├── config.py         # Settings & env vars
│   │   ├── models.py         # Hugging Face API client
│   │   ├── routes.py         # API endpoint definitions
│   │   ├── schemas.py        # Pydantic request/response models
│   │   └── services.py       # PDF processing & QA logic
│   ├── main.py               # FastAPI entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.jsx
│   │   │   ├── FileUpload.jsx
│   │   │   └── ChatInterface.jsx
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

## Tech Stack

| Layer    | Technology                                     |
| -------- | ---------------------------------------------- |
| Backend  | Python, FastAPI, requests, pypdf, Hugging Face Router API |
| Frontend | React 18, Vite, Axios                          |
| Design   | Neobrutalism (Space Grotesk + Space Mono fonts) |

---

## Features

- PDF text extraction with page-level tracking
- No local model downloads on the host machine
- Lightweight chunk retrieval using local text matching
- AI-generated answers using hosted Hugging Face instruct models
- Automatic fallback across supported provider models for reliability
- Source citations with page numbers and relevance scores
- Drag-and-drop file upload
- Chat interface with conversation history
- Fully responsive layout (desktop / tablet / mobile)
- Neobrutalism UI theme (bold borders, strong shadows, vivid colors)

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- A [HuggingFace](https://huggingface.co/settings/tokens) access token

### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env         # Windows
# cp .env.example .env         # macOS / Linux
# Then edit .env and add your HuggingFace token
# Optional: change HF_QA_MODEL / HF_FALLBACK_MODELS to other hosted instruct models

# Start the API server
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (proxies /api → backend:8000)
npm run dev
```

Open **http://localhost:5173** in your browser.

If port 5173 is already in use, Vite will move to another port such as `5174`.

---

## API Reference

| Method | Endpoint      | Description                    |
| ------ | ------------- | ------------------------------ |
| POST   | `/api/upload` | Upload and process a PDF file  |
| POST   | `/api/ask`    | Ask a question about the PDF   |
| GET    | `/api/health` | Health check / model status    |

---

## How It Works

1. **Upload** — PDF text is extracted page-by-page using pypdf
2. **Chunk** — Text is split into overlapping 500-char chunks with page tracking
3. **Retrieve** — Relevant chunks are selected locally using keyword overlap scoring
4. **Prompt** — The selected context and user question are assembled into one prompt
5. **Infer** — The prompt is sent to the Hugging Face Inference API
6. **Cite** — Answer is returned with source chunks, page numbers, and relevance scores

## Notes

- The server requires a valid `HF_TOKEN` in `backend/.env`.
- No embedding model, vector database, TensorFlow, or PyTorch model runs locally.
- The first request to a hosted model may be slower if the model is cold.
- Default model order is `Qwen/Qwen2.5-7B-Instruct`, then `meta-llama/Llama-3.1-8B-Instruct`.
