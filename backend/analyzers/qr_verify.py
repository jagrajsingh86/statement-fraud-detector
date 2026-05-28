from models import CheckResult

CHECK_ID = "qr_verify"
CHECK_NAME = "QR Code / Barcode Validation"


async def run(ctx) -> CheckResult:
    return CheckResult(
        check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
        summary="QR verification not implemented in MVP",
        details=["Planned for v2 using pyzbar."],
    )
