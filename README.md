# Bank Statement Fraud Detector

Local web app for university finance teams to scan international-student bank statement PDFs for tampering, manipulation, or forgery. Runs 10 detection checks across 5 layers plus a cross-applicant duplicate fingerprint database, and surfaces a composite risk score (0–100).

This repo is the **MVP build** of `BANK_STATEMENT_FRAUD_DETECTOR_SPEC.md`. Six analyzers ship with real logic; the remaining five are scaffolded as `SKIPPED` and will be filled out in v2.

| Status | Check |
|--------|-------|
| ✅ | Metadata (creator/producer/dates) |
| ✅ | Structure (content streams, incremental saves, annotations) |
| ✅ | Fonts (family count, embedding, system fonts) |
| ✅ | Balance reconciliation (Gemini extraction → running balance) |
| ✅ | Dates (chronology, statement period, holidays, weekends) |
| ✅ | Cross-applicant duplicate fingerprints |
| 🟡 | Signature (minimal: presence detection only) |
| ⏳ | ELA, Alignment, Benford, QR/barcode (scaffolded, planned v2) |

## Setup

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`pyzbar` needs the native zbar library:

```bash
# macOS
brew install zbar

# Debian / Ubuntu
sudo apt-get install libzbar0
```

### 2. Environment

Create `.env` at the repo root (copy from `.env.example`):

```
GEMINI_API_KEY=your_real_key_here
```

The Gemini key powers transaction-table extraction (the highest-value check). Without it, the balance and date checks will return `SKIPPED` and the rest of the pipeline still runs.

### 3. Run backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Verify: `curl http://localhost:8000/api/health` → `{"status":"ok","gemini_connected":true}`.

### 4. Run frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Usage

1. Open **Scan**, fill student name + optional bank/country (ISO-2, e.g. `IN`, `CN`, `GB`).
2. Drop a PDF statement and click **Analyse**.
3. Review the risk gauge, check cards, and full findings panel.
4. Re-uploading the same file → **DuplicateAlert** flags it as an exact match.
5. **History** lists every prior scan and supports filtering by min risk score and search.

## Tests

```bash
cd backend
source venv/bin/activate
pytest ../tests
```

## API

| Method | Path | Purpose |
|--------|------|---------|
| `POST` | `/api/analyze` | Upload PDF + metadata, get full `AnalysisReport` |
| `GET` | `/api/history` | List prior scans (paginated, filterable) |
| `GET` | `/api/analysis/{id}` | Fetch a stored report |
| `GET` | `/api/duplicates/{id}` | Fingerprint matches against other scans |
| `DELETE` | `/api/analysis/{id}` | Delete a scan and its upload |
| `GET` | `/api/health` | Health probe + Gemini connectivity |

## Deployment

**Backend → Railway, frontend → Vercel.** The repo is already wired for both.

### Backend on Railway

1. Push this repo to GitHub.
2. In Railway, **New Project → Deploy from GitHub repo** → select `statement-fraud-detector`. Railway will pick up `railway.json` and build `backend/Dockerfile`.
3. Add environment variables in the Railway service:
   - `GEMINI_API_KEY` — your real key
   - `DATA_DIR=/data`
   - `CORS_ORIGINS=https://<your-vercel-domain>.vercel.app` (add the Vercel URL after step below)
4. Add a **Volume** mounted at `/data` so the SQLite DB and uploaded PDFs survive deploys.
5. Once deployed, copy the public URL (e.g. `https://statement-fraud-detector-production.up.railway.app`). Verify `/api/health` returns ok.

### Frontend on Vercel

1. In Vercel, **Add New Project** → import the same GitHub repo.
2. **Root Directory** = `frontend`. Framework preset = Vite (auto-detected via `vercel.json`).
3. Add environment variable:
   - `VITE_API_URL=https://<your-railway-domain>`
4. Deploy. Copy the resulting Vercel URL, paste it into Railway's `CORS_ORIGINS` var, and redeploy the backend so CORS lets the frontend call it.

## Architecture

- **Backend**: FastAPI + SQLAlchemy/SQLite. Analyzers live in `backend/analyzers/`, one file per check, each exposing `async def run(ctx)`. The orchestrator runs them in parallel and aggregates results via the weighted scorer in `services/scoring.py`.
- **Frontend**: Vite + React 18 + Tailwind. Two pages: `ScanPage` (upload → analyze → results) and `HistoryPage` (table + detail modal).
- **Duplicates**: Every scan computes SHA-256, content, layout, and font-set fingerprints; cross-matches are persisted in `document_fingerprints` and the value of the database compounds with every scan.
