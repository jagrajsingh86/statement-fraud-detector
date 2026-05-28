from models import CheckResult

CHECK_ID = "alignment"
CHECK_NAME = "Text Alignment & Grid Analysis"


async def run(ctx) -> CheckResult:
    return CheckResult(
        check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
        summary="Alignment analysis not implemented in MVP",
        details=["Planned for v2: column x-coordinate stddev analysis."],
    )
