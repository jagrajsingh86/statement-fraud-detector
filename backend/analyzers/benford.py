from models import CheckResult

CHECK_ID = "benford"
CHECK_NAME = "Benford's Law Analysis"


async def run(ctx) -> CheckResult:
    return CheckResult(
        check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
        summary="Benford analysis not implemented in MVP",
        details=["Planned for v2. Requires ≥50 transactions and chi-squared/MAD test."],
    )
