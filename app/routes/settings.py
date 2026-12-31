from flask import Blueprint, render_template, request, flash, redirect, url_for
from ..extensions import db
from ..models import AppSetting
from ..services.categorization_service import CategorizationService

bp = Blueprint("settings", __name__)


@bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "test_ai" in request.form:
            svc = CategorizationService()
            result = svc.suggest("test transaction for salary")
            if result and result.get("suggestion"):
                flash("AI connection OK.", "success")
            else:
                flash(f"AI check: {(result or {}).get('error', 'Not configured')}", "error")
        return redirect(url_for("settings.index"))
    svc = CategorizationService()
    return render_template(
        "settings.html",
        ai_enabled=svc.is_available(),
        model=svc.model,
        api_configured=bool(svc.api_key),
    )