from datetime import date, timedelta
import calendar

def resolve_period(period, year=None, month=None, start=None, end=None):
    """Return (start_date, end_date_exclusive)."""
    today = date.today()
    if period == "today":
        return today, today + timedelta(days=1)
    if period == "yesterday":
        return today - timedelta(days=1), today
    if period == "this_week":
        s = today - timedelta(days=today.weekday())
        return s, s + timedelta(days=7)
    if period == "last_week":
        s = today - timedelta(days=today.weekday() + 7)
        return s, s + timedelta(days=7)
    if period == "this_month":
        s = date(today.year, today.month, 1)
        return s, _first_of_next_month(s)
    if period == "last_month":
        s = _first_of_prev_month(date(today.year, today.month, 1))
        return s, _first_of_next_month(s)
    if period == "last_3_months":
        s = _shift_months(date(today.year, today.month, 1), -3)
        return s, _first_of_next_month(date(today.year, today.month, 1))
    if period == "last_6_months":
        s = _shift_months(date(today.year, today.month, 1), -6)
        return s, _first_of_next_month(date(today.year, today.month, 1))
    if period == "this_year":
        return date(today.year, 1, 1), date(today.year + 1, 1, 1)
    if period == "last_year":
        return date(today.year - 1, 1, 1), date(today.year, 1, 1)
    if period == "specific_month":
        if year in (None, "") or month in (None, ""):
            raise ValueError("Year and month are required for a specific month.")
        try:
            s = date(int(year), int(month), 1)
        except (TypeError, ValueError):
            raise ValueError("Invalid year or month.") from None
        return s, _first_of_next_month(s)
    if period == "custom":
        if not start or not end:
            raise ValueError("Both start and end dates are required for a custom range.")
        s = _parse_date(start); e = _parse_date(end)
        if not s or not e:
            raise ValueError("Invalid custom date range")
        if e < s:
            raise ValueError("End date must be after start date")
        return s, e + timedelta(days=1)
    if period == "all":
        return None, None
    # default
    return None, None

def _parse_date(v):
    if isinstance(v, date):
        return v
    if not v:
        return None
    try:
        y, m, d = map(int, str(v).split("-"))
        return date(y, m, d)
    except Exception:
        return None

def _shift_months(d, months):
    m = d.month - 1 + months
    y = d.year + m // 12
    m = m % 12 + 1
    return date(y, m, 1)

def _first_of_next_month(d):
    return _shift_months(d, 1)

def _first_of_prev_month(d):
    return _shift_months(d, -1)

def month_range(year, month):
    start = date(year, month, 1)
    return start, _first_of_next_month(start)