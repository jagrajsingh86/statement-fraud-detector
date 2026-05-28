import asyncio
import time
from datetime import datetime

from models import AnalysisReport, CheckResult, DuplicateMatch
from services.pdf_service import load_pdf, render_pages
from services.gemini_service import GeminiService, GeminiUnavailable
from services.scoring import compute_score

from analyzers import metadata, structure, signature, fonts, ela, alignment
from analyzers import balance, benford, dates, qr_verify, duplicates


CHECK_ORDER = ["metadata", "structure", "signature", "fonts", "ela",
               "alignment", "balance", "benford", "dates", "qr_verify"]


async def _safe(fn, ctx, check_id: str, check_name: str) -> CheckResult:
    try:
        return await fn(ctx)
    except Exception as e:
        return CheckResult(check_id=check_id, check_name=check_name, status="error",
                           summary=f"Check crashed: {e}", details=[str(e)])


async def analyze(file_path: str, analysis_id: str, *, student_name: str = "",
                  claimed_bank: str | None = None, claimed_country: str | None = None,
                  filename: str = "") -> AnalysisReport:
    started = time.time()
    ctx = load_pdf(file_path, claimed_bank=claimed_bank, claimed_country=claimed_country,
                   student_name=student_name)
    try:
        # Render images for Gemini (single page rasterization)
        try:
            ctx.page_images_200 = render_pages(ctx, dpi=200)
        except Exception:
            ctx.page_images_200 = []

        # Gemini extraction (best-effort)
        gemini = GeminiService()
        if gemini.available and ctx.page_images_200:
            try:
                ctx.extracted_data = await gemini.extract_transactions(ctx.page_images_200)
            except GeminiUnavailable:
                ctx.extracted_data = None
            except Exception:
                ctx.extracted_data = None

        # Run independent checks in parallel
        independent = await asyncio.gather(
            _safe(metadata.run, ctx, "metadata", "PDF Metadata Analysis"),
            _safe(structure.run, ctx, "structure", "PDF Structure & Layer Inspection"),
            _safe(signature.run, ctx, "signature", "Digital Signature Verification"),
            _safe(fonts.run, ctx, "fonts", "Font Consistency Analysis"),
            _safe(ela.run, ctx, "ela", "Error Level Analysis"),
            _safe(alignment.run, ctx, "alignment", "Text Alignment & Grid Analysis"),
            _safe(balance.run, ctx, "balance", "Running Balance Recalculation"),
            _safe(benford.run, ctx, "benford", "Benford's Law Analysis"),
            _safe(dates.run, ctx, "dates", "Date, Weekday & Holiday Validation"),
            _safe(qr_verify.run, ctx, "qr_verify", "QR Code / Barcode Validation"),
        )

        # Duplicate detection (sync DB write; also returns matches)
        dup_result, matches = duplicates.find_and_store(ctx, analysis_id)

        all_checks = list(independent) + [dup_result]
        ordered = sorted(all_checks, key=lambda c: CHECK_ORDER.index(c.check_id)
                         if c.check_id in CHECK_ORDER else 99)

        score, level, contributions = compute_score([c.model_dump() for c in ordered])
        # Stamp risk_contribution per check
        for c in ordered:
            c.risk_contribution = round(contributions.get(c.check_id, 0.0), 2)

        report = AnalysisReport(
            analysis_id=analysis_id,
            filename=filename or file_path.split("/")[-1],
            student_name=student_name,
            claimed_bank=claimed_bank,
            claimed_country=claimed_country,
            risk_score=score,
            risk_level=level,
            status="complete",
            checks=ordered,
            duplicate_matches=[DuplicateMatch(**m) for m in matches],
            extracted_data=ctx.extracted_data or {},
            processing_time_seconds=round(time.time() - started, 2),
            created_at=datetime.utcnow().isoformat(),
            page_count=ctx.page_count,
            file_size_bytes=len(ctx.raw_bytes),
        )
        return report
    finally:
        ctx.close()
