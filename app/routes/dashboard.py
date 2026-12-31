from flask import Blueprint, render_template
from ..models import Transaction
from ..services import analytics_service
from ..services.filter_service import parse_filters

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    filters = parse_filters({"period": "this_month"})
    dash = analytics_service.build_dashboard(filters)
    empty = dash["totals"]["total_count"] == 0
    return render_template("dashboard.html", dash=dash, empty=empty)