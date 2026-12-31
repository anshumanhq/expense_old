from . import accounting_service
from .filter_service import build_transaction_query


def build_dashboard(filters):
    q, start, end = build_transaction_query(filters)
    t = accounting_service.totals(q)
    cats = accounting_service.category_breakdown(q)
    daily = accounting_service.daily_series(q)
    pm = accounting_service.payment_method_breakdown(q)
    largest = accounting_service.largest_expense(q)
    return {
        "totals": t,
        "categories": cats,
        "daily": daily,
        "payment_methods": pm,
        "largest": largest.to_dict() if largest else None,
        "start": start.isoformat() if start else None,
        "end": end.isoformat() if end else None,
        "filters": filters,
    }