import hashlib
import uuid
from datetime import datetime

from database import SessionLocal, DocumentFingerprint, Analysis
from models import CheckResult

CHECK_ID = "duplicates"
CHECK_NAME = "Cross-Applicant Duplicate Detection"


def _compute_fingerprints(ctx) -> dict[str, str]:
    fps = {"sha256": ctx.sha256}
    # Content hash: all extracted text
    try:
        all_text = "\n".join(page.get_text("text") or "" for page in ctx.doc)
        fps["content"] = hashlib.sha256(all_text.encode("utf-8")).hexdigest()
    except Exception:
        fps["content"] = ""
    # Layout hash: rounded text bbox coordinates
    try:
        coords = []
        for page in ctx.doc:
            for block in page.get_text("dict")["blocks"]:
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        bbox = span.get("bbox", [0, 0, 0, 0])
                        coords.append(tuple(round(c, 0) for c in bbox))
        layout_str = "|".join(",".join(str(c) for c in t) for t in coords)
        fps["layout"] = hashlib.sha256(layout_str.encode("utf-8")).hexdigest()
    except Exception:
        fps["layout"] = ""
    # Font set hash
    try:
        names = set()
        for page in ctx.doc:
            for f in page.get_fonts(full=True):
                base = f[3] or f[4]
                if "+" in base and len(base.split("+")[0]) == 6:
                    base = base.split("+", 1)[1]
                names.add(base)
        fps["font_set"] = hashlib.sha256(",".join(sorted(names)).encode("utf-8")).hexdigest()
    except Exception:
        fps["font_set"] = ""
    return fps


def find_and_store(ctx, analysis_id: str) -> tuple[CheckResult, list[dict]]:
    """Returns (CheckResult, duplicate_matches list)."""
    db = SessionLocal()
    try:
        fps = _compute_fingerprints(ctx)
        matches: list[dict] = []
        seen = set()
        for fp_type, fp_value in fps.items():
            if not fp_value:
                continue
            rows = (
                db.query(DocumentFingerprint, Analysis)
                .join(Analysis, DocumentFingerprint.analysis_id == Analysis.id)
                .filter(DocumentFingerprint.fingerprint_type == fp_type,
                        DocumentFingerprint.fingerprint_value == fp_value,
                        DocumentFingerprint.analysis_id != analysis_id)
                .all()
            )
            for fp_row, a in rows:
                key = (a.id, fp_type)
                if key in seen:
                    continue
                seen.add(key)
                sim = 1.0 if fp_type in ("sha256", "content") else 0.6
                matches.append({
                    "analysis_id": a.id,
                    "student_name": a.student_name,
                    "filename": a.filename,
                    "match_type": fp_type,
                    "similarity": sim,
                    "created_at": a.created_at.isoformat() if a.created_at else "",
                })

        # Persist new fingerprints
        for fp_type, fp_value in fps.items():
            if not fp_value:
                continue
            db.add(DocumentFingerprint(
                id=str(uuid.uuid4()),
                analysis_id=analysis_id,
                fingerprint_type=fp_type,
                fingerprint_value=fp_value,
                created_at=datetime.utcnow(),
            ))
        db.commit()

        details = [f"Fingerprints computed: {list(fps.keys())}"]
        flags = []
        types_matched = {m["match_type"] for m in matches}
        if "sha256" in types_matched or "content" in types_matched:
            flags.append("fail")
            details.append("Exact or content-hash match against a prior submission")
        elif matches:
            flags.append("warning")
            details.append(f"Layout/font template match against {len(matches)} prior submission(s)")
        if not matches:
            details.append("No matches against prior submissions")

        status = "fail" if "fail" in flags else "warning" if "warning" in flags else "pass"
        summary = {
            "pass": "No duplicate or templated matches in database",
            "warning": "Template-level matches found — investigate",
            "fail": "Exact or content duplicate of a prior submission",
        }[status]
        return CheckResult(
            check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
            summary=summary, details=details, evidence={"fingerprints": fps, "match_count": len(matches)},
        ), matches
    finally:
        db.close()


async def run(ctx) -> CheckResult:
    # Placeholder; real entry point is find_and_store called from orchestrator
    return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                       summary="Called via orchestrator")
