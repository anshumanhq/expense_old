from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

def to_paise(rupees):
    """Convert user-entered rupees (str/float/Decimal) to integer paise."""
    if rupees in (None, ""):
        return None
    try:
        d = Decimal(str(rupees))
        if not d.is_finite():
            raise ValueError
        paise = int((d * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, TypeError, ValueError, OverflowError):
        raise ValueError(f"Invalid amount: {rupees!r}")
    if not -(2**63) <= paise <= 2**63 - 1:
        raise ValueError("Amount exceeds the supported paise range.")
    return paise

def paise_to_rupees(paise):
    if paise is None:
        return Decimal("0")
    return (Decimal(paise) / 100).quantize(Decimal("0.01"))

def format_inr(paise):
    """Indian number grouping: 12,50,000.00"""
    if paise is None:
        return "₹0.00"
    rupees = Decimal(paise) / 100
    negative = rupees < 0
    rupees = abs(rupees)
    s = f"{rupees:.2f}"
    intpart, decpart = s.split(".")
    if len(intpart) > 3:
        head, tail = intpart[:-3], intpart[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        intpart = ",".join(parts) + "," + tail
    return ("-" if negative else "") + "₹" + intpart + "." + decpart