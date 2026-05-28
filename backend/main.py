import asyncio
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, UploadFile, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from config import UPLOAD_DIR, MAX_FILE_SIZE_MB, GEMINI_API_KEY, CORS_ORIGINS
from database import init_db, get_db, Analysis, DocumentFingerprint
from models import AnalysisReport, HistoryItem
from analyzers.orchestrator import analyze

app = FastAPI(title="Bank Statement Fraud Detector")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "gemini_connected": bool(GEMINI_API_KEY)}


@app.post("/api/analyze", response_model=AnalysisReport)
async def analyze_endpoint(
    file: UploadFile = File(...),
    student_name: str = Form(""),
    student_id: Optional[str] = Form(None),
    claimed_bank: Optional[str] = Form(None),
    claimed_country: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted")

    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(413, f"File exceeds {MAX_FILE_SIZE_MB}MB limit")

    analysis_id = str(uuid.uuid4())
    safe_name = f"{analysis_id}_{Path(file.filename).name}"
    file_path = Path(UPLOAD_DIR) / safe_name
    with open(file_path, "wb") as f:
        f.write(contents)

    # Persist a placeholder so /api/analysis/{id} can be polled
    row = Analysis(
        id=analysis_id,
        student_name=student_name or "",
        student_id=student_id,
        claimed_bank=claimed_bank,
        claimed_country=claimed_country,
        filename=file.filename,
        file_path=str(file_path),
        file_hash_sha256="",
        risk_score=0.0,
        risk_level="LOW",
        status="in_progress",
        check_results=[],
        extracted_data={},
        page_count=0,
        file_size_bytes=len(contents),
        created_at=datetime.utcnow(),
    )
    db.add(row)
    db.commit()

    try:
        report = await analyze(
            file_path=str(file_path),
            analysis_id=analysis_id,
            student_name=student_name or "",
            claimed_bank=claimed_bank,
            claimed_country=claimed_country,
            filename=file.filename,
        )
    except Exception as e:
        row.status = "error"
        row.check_results = [{"check_id": "system", "check_name": "Pipeline",
                              "status": "error", "summary": str(e), "details": [str(e)],
                              "risk_contribution": 0.0}]
        db.commit()
        raise HTTPException(500, f"Analysis failed: {e}")

    row.risk_score = report.risk_score
    row.risk_level = report.risk_level
    row.status = "complete"
    row.check_results = [c.model_dump() for c in report.checks]
    row.extracted_data = report.extracted_data
    row.processing_time_seconds = report.processing_time_seconds
    row.page_count = report.page_count
    db.commit()

    return report


@app.get("/api/history", response_model=list[HistoryItem])
def history(page: int = Query(1, ge=1), per_page: int = Query(50, ge=1, le=200),
            min_risk_score: float = 0.0, student_id: Optional[str] = None,
            db: Session = Depends(get_db)):
    q = db.query(Analysis).filter(Analysis.risk_score >= min_risk_score)
    if student_id:
        q = q.filter(Analysis.student_id == student_id)
    q = q.order_by(Analysis.created_at.desc()).offset((page - 1) * per_page).limit(per_page)
    return [
        HistoryItem(
            analysis_id=a.id, student_name=a.student_name, student_id=a.student_id,
            filename=a.filename, risk_score=a.risk_score, risk_level=a.risk_level,
            status=a.status, created_at=a.created_at.isoformat() if a.created_at else "",
        )
        for a in q.all()
    ]


@app.get("/api/analysis/{analysis_id}", response_model=AnalysisReport)
def get_analysis(analysis_id: str, db: Session = Depends(get_db)):
    a = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not a:
        raise HTTPException(404, "Not found")
    return AnalysisReport(
        analysis_id=a.id, filename=a.filename, student_name=a.student_name,
        student_id=a.student_id, claimed_bank=a.claimed_bank, claimed_country=a.claimed_country,
        risk_score=a.risk_score, risk_level=a.risk_level, status=a.status,
        checks=a.check_results or [],
        duplicate_matches=[],
        extracted_data=a.extracted_data or {},
        processing_time_seconds=a.processing_time_seconds or 0.0,
        created_at=a.created_at.isoformat() if a.created_at else "",
        page_count=a.page_count or 0, file_size_bytes=a.file_size_bytes or 0,
    )


@app.get("/api/duplicates/{analysis_id}")
def get_duplicates(analysis_id: str, db: Session = Depends(get_db)):
    a = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not a:
        raise HTTPException(404, "Not found")
    my_fps = db.query(DocumentFingerprint).filter(DocumentFingerprint.analysis_id == analysis_id).all()
    matches = []
    seen = set()
    for fp in my_fps:
        rows = (db.query(DocumentFingerprint, Analysis)
                .join(Analysis, DocumentFingerprint.analysis_id == Analysis.id)
                .filter(DocumentFingerprint.fingerprint_type == fp.fingerprint_type,
                        DocumentFingerprint.fingerprint_value == fp.fingerprint_value,
                        DocumentFingerprint.analysis_id != analysis_id).all())
        for fp_row, other in rows:
            key = (other.id, fp.fingerprint_type)
            if key in seen:
                continue
            seen.add(key)
            matches.append({
                "analysis_id": other.id, "student_name": other.student_name,
                "filename": other.filename, "match_type": fp.fingerprint_type,
                "similarity": 1.0 if fp.fingerprint_type in ("sha256", "content") else 0.6,
                "created_at": other.created_at.isoformat() if other.created_at else "",
            })
    return {"analysis_id": analysis_id, "matches": matches}


@app.delete("/api/analysis/{analysis_id}")
def delete_analysis(analysis_id: str, db: Session = Depends(get_db)):
    a = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not a:
        raise HTTPException(404, "Not found")
    if a.file_path and os.path.exists(a.file_path):
        try:
            os.remove(a.file_path)
        except OSError:
            pass
    db.delete(a)
    db.commit()
    return {"deleted": analysis_id}
