from .categorization_service import CategorizationService
from .analytics_service import build_dashboard


def answer_question(filters, question):
    dash = build_dashboard(filters)
    svc = CategorizationService()
    if not svc.is_available():
        return {"error": "AI is not configured. Set OPENROUTER_API_KEY in .env."}
    aggregates = {
        "period": {"start": dash["start"], "end": dash["end"]},
        "totals": dash["totals"],
        "categories": dash["categories"],
        "payment_methods": dash["payment_methods"],
        "largest": dash["largest"],
    }
    return svc.ask(question, aggregates)