from flask import Blueprint, jsonify, request
from ..services.categorization_service import CategorizationService
from ..services.filter_service import parse_filters
from ..services import accounting_service
from ..services.filter_service import build_transaction_query

bp = Blueprint("api", __name__)


@bp.route("/categorize", methods=["POST"])
def categorize():
    data = request.get_json(silent=True) or {}
    desc = (data.get("description") or "").strip()
    ttype = data.get("type")
    if not desc:
        return jsonify({"error": "Description required"}), 400
    svc = CategorizationService()
    if not svc.is_available():
        return jsonify({"error": "AI is not configured."}), 503
    result = svc.suggest(desc, ttype)
    return jsonify(result or {"error": "No suggestion"})


@bp.route("/totals")
def totals():
    try:
        filters = parse_filters(request.args)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    q, start, end = build_transaction_query(filters)
    return jsonify({"totals": accounting_service.totals(q),
                    "start": start.isoformat() if start else None,
                    "end": end.isoformat() if end else None})