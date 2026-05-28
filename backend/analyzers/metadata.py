from datetime import datetime
import re
from models import CheckResult

CHECK_ID = "metadata"
CHECK_NAME = "PDF Metadata Analysis"

EDITING_TOOLS = [
    "Adobe Acrobat", "Acrobat Pro", "Foxit", "iLovePDF", "SmallPDF", "Canva",
    "LibreOffice", "Microsoft Word", "Word", "Chrome", "wkhtmltopdf", "Photoshop",
    "GIMP", "Inkscape", "PDFelement", "Nitro", "Preview", "Pages",
]
BANKING_GENERATORS = [
    "JasperReports", "Oracle BI", "SAP", "Crystal Reports", "Temenos", "Finacle",
    "BIRT", "OpenText", "FOP",
]


def _parse_pdf_date(s):
    if not s:
        return None
    m = re.match(r"D:(\d{4})(\d{2})(\d{2})(\d{2})?(\d{2})?(\d{2})?", s)
    if not m:
        return None
    parts = [int(x) if x else 0 for x in m.groups()]
    try:
        return datetime(parts[0], parts[1] or 1, parts[2] or 1,
                        parts[3], parts[4], parts[5])
    except Exception:
        return None


async def run(ctx) -> CheckResult:
    try:
        meta = dict(ctx.doc.metadata or {})
        creator = (meta.get("creator") or "").strip()
        producer = (meta.get("producer") or "").strip()
        creation = _parse_pdf_date(meta.get("creationDate"))
        modified = _parse_pdf_date(meta.get("modDate"))

        details: list[str] = []
        flags = []

        combined = f"{creator} {producer}".lower()
        editing_hit = next((t for t in EDITING_TOOLS if t.lower() in combined), None)
        banking_hit = next((t for t in BANKING_GENERATORS if t.lower() in combined), None)

        all_empty = not any([creator, producer, meta.get("author"), meta.get("title")])

        if editing_hit:
            flags.append("fail")
            details.append(f"Producer/creator contains known editing tool: '{editing_hit}'")
        if banking_hit:
            details.append(f"Generator matches known banking software: '{banking_hit}'")
        if all_empty:
            flags.append("warning")
            details.append("All metadata fields are empty (stripped) — itself suspicious")

        if creation and modified:
            delta = (modified - creation).total_seconds()
            details.append(f"Created: {creation.isoformat()} | Modified: {modified.isoformat()}")
            if delta > 3600:
                flags.append("fail")
                details.append(f"Modified {delta/3600:.1f}h after creation — re-saved")
            elif delta > 60:
                flags.append("warning")
                details.append("Modified shortly after creation")
        elif creation:
            details.append(f"Created: {creation.isoformat()} (no modDate)")

        if not editing_hit and not banking_hit and not all_empty:
            details.append(f"Creator='{creator or '∅'}' Producer='{producer or '∅'}' — generic, not a known banking generator")
            flags.append("warning")

        if "fail" in flags:
            status = "fail"
        elif "warning" in flags:
            status = "warning"
        else:
            status = "pass"

        summary = {
            "pass": "Metadata consistent with legitimate banking software",
            "warning": "Metadata raises minor concerns",
            "fail": "Metadata indicates this PDF was created or edited by document-editing software",
        }[status]

        return CheckResult(
            check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
            summary=summary, details=details,
            evidence={"raw_metadata": {k: str(v) for k, v in meta.items()}},
        )
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
