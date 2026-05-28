import asyncio
import fitz
import pytest

from analyzers import metadata
from services.pdf_service import load_pdf


def _make_pdf(tmp_path, creator="JasperReports", producer="JasperReports"):
    doc = fitz.open()
    doc.new_page()
    doc.set_metadata({"creator": creator, "producer": producer, "title": "Statement"})
    p = tmp_path / "x.pdf"
    doc.save(str(p))
    doc.close()
    return str(p)


def test_metadata_banking_creator_passes(tmp_path):
    p = _make_pdf(tmp_path)
    ctx = load_pdf(p)
    res = asyncio.run(metadata.run(ctx))
    ctx.close()
    assert res.status in ("pass", "warning")


def test_metadata_editing_tool_fails(tmp_path):
    p = _make_pdf(tmp_path, creator="Adobe Acrobat Pro", producer="Adobe Acrobat Pro")
    ctx = load_pdf(p)
    res = asyncio.run(metadata.run(ctx))
    ctx.close()
    assert res.status == "fail"
    assert any("Adobe" in d for d in res.details)
