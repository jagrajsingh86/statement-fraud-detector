from models import CheckResult

CHECK_ID = "balance"
CHECK_NAME = "Running Balance Recalculation"


async def run(ctx) -> CheckResult:
    try:
        data = ctx.extracted_data
        if not data:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                               summary="Transaction extraction unavailable (Gemini not configured or failed)",
                               details=["Add GEMINI_API_KEY to .env to enable this check."])

        txns = data.get("transactions") or []
        opening = data.get("opening_balance")
        closing = data.get("closing_balance")

        if not txns:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                               summary="No transactions extracted",
                               details=["The PDF may not be a parseable bank statement."])

        details = [f"Extracted {len(txns)} transactions",
                   f"Opening balance: {opening}, Closing balance: {closing}"]
        mismatches = []
        rounding_diffs = []

        running = opening if isinstance(opening, (int, float)) else None
        for idx, t in enumerate(txns):
            debit = t.get("debit") or 0
            credit = t.get("credit") or 0
            stated = t.get("balance")
            if running is None:
                running = stated
                continue
            running = running + (credit or 0) - (debit or 0)
            if isinstance(stated, (int, float)):
                diff = abs(running - stated)
                if diff > 0.05:
                    mismatches.append({"row": idx, "date": t.get("date"), "expected": round(running, 2),
                                        "stated": stated, "diff": round(diff, 2)})
                elif diff > 0.01:
                    rounding_diffs.append(idx)

        # Closing reconciliation
        total_credits = sum((t.get("credit") or 0) for t in txns)
        total_debits = sum((t.get("debit") or 0) for t in txns)
        closing_check = None
        if isinstance(opening, (int, float)) and isinstance(closing, (int, float)):
            expected_close = opening + total_credits - total_debits
            closing_check = {"expected": round(expected_close, 2), "stated": closing,
                             "diff": round(abs(expected_close - closing), 2)}
            details.append(
                f"Total credits {total_credits:.2f} − total debits {total_debits:.2f} → "
                f"expected close {expected_close:.2f}, stated {closing:.2f}"
            )

        if mismatches:
            status = "fail"
            details.append(f"{len(mismatches)} row(s) with balance mismatch > 0.05")
            for m in mismatches[:5]:
                details.append(f"  Row {m['row']} ({m['date']}): expected {m['expected']} got {m['stated']} (Δ {m['diff']})")
        elif closing_check and closing_check["diff"] > 0.05:
            status = "fail"
            details.append(f"Closing balance does not reconcile (Δ {closing_check['diff']})")
        elif rounding_diffs:
            status = "warning"
            details.append(f"{len(rounding_diffs)} row(s) with small rounding differences (0.01–0.05)")
        else:
            status = "pass"

        summary = {
            "pass": "All running balances reconcile correctly",
            "warning": "Minor rounding differences only",
            "fail": "Balance reconciliation failed — strong fraud indicator",
        }[status]

        return CheckResult(
            check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
            summary=summary, details=details,
            evidence={"mismatches": mismatches[:20], "closing_check": closing_check,
                      "transaction_count": len(txns)},
        )
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
