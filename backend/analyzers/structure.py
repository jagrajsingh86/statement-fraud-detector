from models import CheckResult

CHECK_ID = "structure"
CHECK_NAME = "PDF Structure & Layer Inspection"


async def run(ctx) -> CheckResult:
    try:
        details = []
        flags = []
        evidence = {}

        # Incremental saves: count %%EOF markers
        eof_count = ctx.raw_bytes.count(b"%%EOF")
        evidence["eof_markers"] = eof_count
        details.append(f"%%EOF markers: {eof_count}")
        if eof_count > 1:
            flags.append("warning")
            details.append("Incremental save detected (PDF was opened and re-saved)")

        # Per-page content stream count
        stream_counts = []
        max_streams = 0
        if ctx.pike is not None:
            for i, page in enumerate(ctx.pike.pages):
                try:
                    contents = page.get("/Contents")
                    if contents is None:
                        count = 0
                    elif isinstance(contents, list) or hasattr(contents, "__len__") and not hasattr(contents, "read_bytes"):
                        try:
                            count = len(contents)
                        except Exception:
                            count = 1
                    else:
                        count = 1
                    stream_counts.append(count)
                    max_streams = max(max_streams, count)
                except Exception:
                    stream_counts.append(-1)
        evidence["content_streams_per_page"] = stream_counts
        details.append(f"Content streams per page: {stream_counts}")
        if max_streams >= 3:
            flags.append("fail")
            details.append(f"Page with {max_streams} content streams — typical of overlay edits")
        elif max_streams == 2:
            flags.append("warning")
            details.append("Page with 2 content streams — possible overlay")

        # Annotations / form fields
        annot_count = 0
        for page in ctx.doc:
            annots = list(page.annots() or [])
            annot_count += len(annots)
        evidence["annotation_count"] = annot_count
        if annot_count > 0:
            details.append(f"{annot_count} annotation(s) found — bank statements rarely have these")
            flags.append("warning")

        if "fail" in flags:
            status = "fail"
        elif "warning" in flags:
            status = "warning"
        else:
            status = "pass"

        summary = {
            "pass": "PDF object structure is clean",
            "warning": "PDF structure has minor anomalies",
            "fail": "PDF structure shows clear signs of editing (multiple content streams/overlays)",
        }[status]

        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
                           summary=summary, details=details, evidence=evidence)
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
