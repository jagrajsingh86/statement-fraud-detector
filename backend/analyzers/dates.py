from datetime import date, datetime
import re
from models import CheckResult

CHECK_ID = "dates"
CHECK_NAME = "Date, Weekday & Holiday Validation"


def _parse_date(s):
    if not s:
        return None
    if isinstance(s, date):
        return s
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        try:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except Exception:
            return None
    return None


async def run(ctx) -> CheckResult:
    try:
        data = ctx.extracted_data
        if not data:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                               summary="Transaction extraction unavailable",
                               details=["Requires Gemini extraction."])
        txns = data.get("transactions") or []
        if not txns:
            return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="skipped",
                               summary="No transactions to validate")

        dates_parsed = [(i, _parse_date(t.get("date"))) for i, t in enumerate(txns)]
        invalid = [i for i, d in dates_parsed if d is None]
        dates_only = [d for _, d in dates_parsed if d]

        details = [f"{len(dates_only)} valid dates out of {len(txns)}"]
        flags = []

        # Chronology
        out_of_order = sum(1 for a, b in zip(dates_only, dates_only[1:]) if b < a)
        if out_of_order > 0:
            flags.append("fail")
            details.append(f"{out_of_order} date(s) out of chronological order")

        # Statement period
        ps = _parse_date(data.get("statement_period_start"))
        pe = _parse_date(data.get("statement_period_end"))
        outside = []
        if ps and pe:
            outside = [d for d in dates_only if d < ps or d > pe]
            if outside:
                flags.append("fail")
                details.append(f"{len(outside)} transactions outside stated period {ps}–{pe}")

        # Weekend transactions
        sundays = [d for d in dates_only if d.weekday() == 6]
        if sundays:
            details.append(f"{len(sundays)} Sunday transaction(s)")
            flags.append("warning")

        # Holiday detection
        country = (ctx.claimed_country or "").upper()
        holiday_hits = []
        if country and dates_only:
            try:
                import holidays as hol
                cal = hol.country_holidays(country, years=sorted({d.year for d in dates_only}))
                holiday_hits = [d for d in dates_only if d in cal]
                if holiday_hits:
                    details.append(f"{len(holiday_hits)} transaction(s) on {country} public holidays: "
                                   + ", ".join(str(d) for d in holiday_hits[:5]))
                    if len(holiday_hits) >= 3:
                        flags.append("fail")
                    else:
                        flags.append("warning")
            except Exception as e:
                details.append(f"Holiday lookup unavailable for '{country}': {e}")

        if invalid:
            flags.append("warning")
            details.append(f"{len(invalid)} unparseable date(s)")

        if "fail" in flags:
            status = "fail"
        elif "warning" in flags:
            status = "warning"
        else:
            status = "pass"

        summary = {
            "pass": "Dates are chronological, in-period, and on banking days",
            "warning": "Some date anomalies detected",
            "fail": "Date anomalies suggest fabrication",
        }[status]

        return CheckResult(
            check_id=CHECK_ID, check_name=CHECK_NAME, status=status,
            summary=summary, details=details,
            evidence={"out_of_order": out_of_order, "outside_period": len(outside),
                      "holiday_count": len(holiday_hits), "sunday_count": len(sundays)},
        )
    except Exception as e:
        return CheckResult(check_id=CHECK_ID, check_name=CHECK_NAME, status="error",
                           summary=f"Error: {e}", details=[str(e)])
