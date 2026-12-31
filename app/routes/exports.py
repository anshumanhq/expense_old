from flask import Blueprint, render_template, request, send_file, flash, Response
from ..services.filter_service import parse_filters, build_transaction_query
from ..services import accounting_service, export_service, import_service
from ..models import Transaction
from datetime import datetime
from ..extensions import db

bp = Blueprint("exports", __name__)


@bp.route("/")
def index():
    return render_template("import_export.html")


@bp.route("/csv")
def csv_export():
    filters = parse_filters(request.args)
    q, start, end = build_transaction_query(filters)
    text = export_service.transactions_csv(q)
    meta = f"# Period {start or 'all'} to {end or 'all'}\n"
    return Response(
        meta + text,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=transactions_{_ts()}.csv"},
    )


@bp.route("/summary.csv")
def summary_csv():
    filters = parse_filters(request.args)
    q, start, end = build_transaction_query(filters)
    totals = accounting_service.totals(q)
    breakdown = accounting_service.category_breakdown(q)
    text = export_service.summary_csv(breakdown, totals)
    return Response(
        text, mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=summary_{_ts()}.csv"},
    )


@bp.route("/excel")
def excel_export():
    filters = parse_filters(request.args)
    q, start, end = build_transaction_query(filters)
    totals = accounting_service.totals(q)
    breakdown = accounting_service.category_breakdown(q)
    buf = export_service.build_excel(
        q, breakdown, totals,
        filters_meta={"start": start.isoformat() if start else None,
                      "end": end.isoformat() if end else None},
    )
    return send_file(
        buf, as_attachment=True,
        download_name=f"expense_report_{_ts()}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@bp.route("/import", methods=["POST"])
def csv_import():
    f = request.files.get("file")
    if not f or not f.filename:
        flash("No file selected.", "error")
        return render_template("import_export.html", preview=None)
    try:
        text = f.read().decode("utf-8")
    except UnicodeDecodeError:
        flash("File must be UTF-8 encoded.", "error")
        return render_template("import_export.html", preview=None)

    headers, rows, errors = import_service.preview_rows(text)
    if request.form.get("confirm") == "1":
        if errors:
            flash("Fix all invalid CSV rows before importing. No rows were imported.", "error")
            return render_template(
                "import_export.html",
                preview={"headers": headers, "rows": rows[:50],
                         "errors": errors, "total": len(rows)},
            )
        if not rows:
            flash("No valid rows to import.", "error")
            return render_template("import_export.html",
                                   preview={"rows": [], "errors": errors})
        result = import_service.commit_import(rows, skip_duplicates=True)
        flash(f"Imported {result['created']} transactions. Skipped {result['skipped']} duplicates.", "success")
        return render_template("import_export.html", preview=None)
    return render_template("import_export.html",
                           preview={"headers": headers, "rows": rows[:50],
                                    "errors": errors, "total": len(rows)})


def _ts():
    return datetime.now().strftime("%Y%m%d_%H%M%S")