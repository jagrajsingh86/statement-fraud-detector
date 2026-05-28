WEIGHTS = {
    "metadata": 15,
    "structure": 15,
    "signature": 10,
    "fonts": 10,
    "ela": 8,
    "alignment": 7,
    "balance": 20,
    "benford": 5,
    "dates": 5,
    "qr_verify": 5,
}
# duplicates: separate alert, weight 0


STATUS_MULT = {
    "pass": 0.0,
    "warning": 0.4,
    "fail": 1.0,
}


def compute_score(checks: list) -> tuple[float, str, dict]:
    """checks: list of CheckResult-like objects/dicts with check_id and status.
    Returns (score 0-100, risk_level, per_check_contribution)."""
    total_active_weight = 0.0
    risk_points = 0.0
    contributions: dict[str, float] = {}
    for c in checks:
        cid = c["check_id"] if isinstance(c, dict) else c.check_id
        status = c["status"] if isinstance(c, dict) else c.status
        weight = WEIGHTS.get(cid, 0)
        if weight == 0:
            contributions[cid] = 0.0
            continue
        if status in ("error", "skipped"):
            continue
        total_active_weight += weight
        mult = STATUS_MULT.get(status, 0.0)
        points = mult * weight
        risk_points += points
        contributions[cid] = points
    if total_active_weight == 0:
        return 0.0, "LOW", contributions
    score = (risk_points / total_active_weight) * 100
    return round(score, 1), level_for(score), contributions


def level_for(score: float) -> str:
    if score <= 25:
        return "LOW"
    if score <= 50:
        return "MEDIUM"
    if score <= 75:
        return "HIGH"
    return "CRITICAL"
