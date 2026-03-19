# ML Legal Decision Support System
### NIT Goa — Full Stack Application

A complete AI-powered legal intelligence platform that processes raw FIR text through a 5-phase ML pipeline to produce crime classification, IPC section predictions, case priority, and similar case retrieval.

---

## Project Structure

```
ml-legal-system/
├── backend/                  # FastAPI Python backend
│   ├── app/
│   │   ├── api/              # Route handlers
│   │   ├── core/             # Config, settings
│   │   ├── models/           # ML model loaders
│   │   ├── services/         # Pipeline business logic
│   │   └── schemas/          # Pydantic request/response models
│   ├── requirements.txt
│   └── main.py
├── frontend/                 # React + Vite frontend
│   ├── src/
│   │   ├── components/       # UI components
│   │   ├── pages/            # Page views
│   │   ├── hooks/            # Custom React hooks
│   │   └── lib/              # API client, utils
│   ├── package.json
│   └── index.html
├── scripts/
│   ├── generate_dataset.py   # Synthetic dataset generator (10k cases)
│   └── train_models.py       # Model fine-tuning scripts
└── docs/
    └── API.md
```

---

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Generate synthetic dataset
cd ../scripts
python generate_dataset.py

# Train/fine-tune models (requires GPU recommended)
python train_models.py

# Start API server
cd ../backend
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
# Visit http://localhost:5173
```

### 3. First-Time Model Download

On first run, the backend will automatically download from HuggingFace:
- `facebook/bart-large-cnn` (Summarizer)
- `bert-base-uncased` (Classification + IPC)
- `sentence-transformers/all-MiniLM-L6-v2` (Retriever)

Models are cached in `backend/model_cache/`. This requires ~8GB disk and a stable internet connection.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, TailwindCSS, Framer Motion |
| Backend | Python 3.10+, FastAPI, Uvicorn |
| ML | HuggingFace Transformers, Scikit-learn, FAISS |
| Database | PostgreSQL (cases), FAISS (vector store) |
| Deployment | Docker Compose |

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/analyze` | Run full pipeline on FIR text |
| POST | `/api/v1/summarize` | Summarize FIR text only |
| GET  | `/api/v1/cases` | List stored cases |
| GET  | `/api/v1/similar/{case_id}` | Get similar past cases |
| GET  | `/api/v1/health` | Health check |

---

## Environment Variables

Copy `.env.example` to `.env` and fill in values.

```env
DATABASE_URL=postgresql://user:password@localhost:5432/legal_db
MODEL_CACHE_DIR=./model_cache
FAISS_INDEX_PATH=./faiss_index
LOG_LEVEL=INFO
```
