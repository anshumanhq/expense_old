def validate_filters(filters):
    """Raise ValueError on invalid combinations."""
    mn = filters.get("min_amount_paise")
    mx = filters.get("max_amount_paise")
    if mn is not None and mx is not None and mn > mx:
        raise ValueError("Minimum amount cannot exceed maximum amount.")
    t = filters.get("type")
    if t and t not in ("debit", "credit", "transfer", "all"):
        raise ValueError("Invalid transaction type.")