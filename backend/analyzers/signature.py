from models import CheckResult

CHECK_ID = "signature"
CHECK_NAME = "Digital Signature Verification"

ALWAYS_SIGNS = {"hdfc bank", "icici bank", "state bank of india", "bank of china", "dbs bank"}


async def run(ctx) -> CheckResult:
    try:
        # Minimal detection: look for /Sig in catalog or pages
        has_sig = False
        try:
            if ctx.pike is not None:
                root = ctx.pike.Root
                if "/AcroForm" in root.keys():
                    acro = root["/AcroForm"]
                    if "/SigFlags" in acro.keys():
                        has_sig = True
        except Exception:
            pass

        bank = (ctx.claimed_bank or "").strip().lower()
        bank_always_signs = bank in ALWAYS_SIGNS

        if has_sig:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="pass",
                               summary="Digital signature present",
                               details=["Signature dictionary detected (full chain validation not implemented in MVP)"])
        if bank_always_signs:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="fail",
                               summary=f"Claimed bank '{ctx.claimed_bank}' always signs its PDFs, but no signature found",
                               details=[])
        if bank:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="warning",
                               summary="No signature — claimed bank not in 'always signs' list",
                               details=[f"Bank: {ctx.claimed_bank}"])
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                           summary="No claimed bank and no signature; insufficient context",
                           details=["Provide claimed_bank to enable this check."])
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
