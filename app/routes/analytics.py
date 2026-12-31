from flask import Blueprint, render_template, request, flash, jsonify
from ..models import Category
from ..services.filter_service import parse_filters
from ..services.analytics_service import build_dashboard
from ..services.ai_insights_service import answer_question

bp = Blueprint("analytics", __name__)


@bp.route("/")
def index():
    try:
        filters = parse_filters(request.args)
    except ValueError as e:
        flash(str(e), "error")
        filters = parse_filters({"period": "this_month"})
    dash = build_dashboard(filters)
    return render_template(
        "analytics.html",
        dash=dash,
        filters=filters,
        categories=Category.query.order_by(Category.name).all(),
        active_filters=request.args,
    )


@bp.route("/ask", methods=["POST"])
def ask():
    try:
        filters = parse_filters(request.form)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    q = request.form.get("question", "").strip()
    if not q:
        return jsonify({"error": "Empty question."}), 400
    return jsonify(answer_question(filters, q))