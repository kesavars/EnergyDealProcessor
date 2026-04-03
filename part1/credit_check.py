"""Mock credit check — local only, per Energetech screening spec."""


def check_credit(counterparty_name: str, volume_mmbtu: float) -> dict:
    """
    Mock credit check. Returns approval status based on simple rules:
    - Volume > 100,000 MMBtu: rejected ("exceeds single-deal limit")
    - Counterparty name contains "Restricted": rejected ("counterparty on restricted list")
    - Volume > 60,000 MMBtu: flagged ("requires senior approval")
    - Otherwise: approved
    """
    base = {
        "counterparty": counterparty_name,
        "volume": volume_mmbtu,
    }
    if volume_mmbtu > 100_000:
        return {
            **base,
            "status": "rejected",
            "message": "exceeds single-deal limit",
        }
    if "Restricted" in counterparty_name:
        return {
            **base,
            "status": "rejected",
            "message": "counterparty on restricted list",
        }
    if volume_mmbtu > 60_000:
        return {
            **base,
            "status": "flagged",
            "message": "requires senior approval",
        }
    return {
        **base,
        "status": "approved",
        "message": "within standard limits",
    }
