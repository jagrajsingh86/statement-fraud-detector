from models import CheckResult

CHECK_ID = "ela"
CHECK_NAME = "Error Level Analysis"


async def run(ctx) -> CheckResult:
    return CheckResult(
        check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
        summary="ELA not implemented in MVP",
        details=["Planned for v2. Most valuable for scanned/photographed statements."],
    )
