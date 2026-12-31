import csv
import io
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from ..models import Transaction
from ..utils.money import paise_to_rupees, format_inr
from . import accounting_service


FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _safe(v):
    """Neutralize CSV/Excel formula injection."""
    if v is None:
        return ""
    s = str(v)
    if s and s[0] in FORMULA_PREFIXES:
        return "'" + s
    return s


def transactions_csv(query, filters_meta=None):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Date", "Type", "Amount (INR)", "Description", "Category",
                "Subcategory", "Account", "Payment Method", "Notes",
                "Is Recurring", "Is Essential", "Transfer Group ID",
                "Transfer To Account"])
    for t in query.order_by(Transaction.transaction_date, Transaction.id).yield_per(500):
        w.writerow([
            t.transaction_date.isoformat(),
            t.transaction_type,
            f"{paise_to_rupees(t.amount_paise):.2f}",
            _safe(t.description),
            _safe(t.category.name if t.category else ""),
            _safe(t.subcategory or ""),
            _safe(t.account or ""),
            _safe(t.payment_method or ""),
            _safe(t.notes or ""),
            t.is_recurring,
            t.is_essential,
            _safe(t.transfer_group_id or ""),
            _safe(t.transfer_to_account or ""),
        ])
    return out.getvalue()


def summary_csv(breakdown, totals):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Category", "Total (INR)", "Transactions", "Average (INR)", "Percent"])
    for row in breakdown:
        w.writerow([_safe(row["name"]),
                    f"{paise_to_rupees(row['total_paise']):.2f}",
                    row["count"],
                    f"{paise_to_rupees(row['avg_paise']):.2f}",
                    row["pct"]])
    w.writerow([])
    w.writerow(["Total Expenses", f"{paise_to_rupees(totals['expense_paise']):.2f}"])
    w.writerow(["Total Income", f"{paise_to_rupees(totals['income_paise']):.2f}"])
    w.writerow(["Net Cash Flow", f"{paise_to_rupees(totals['net_paise']):.2f}"])
    return out.getvalue()


def build_excel(query, breakdown, totals, filters_meta=None, budgets=None):
    wb = Workbook()
    bold = Font(bold=True)
    fill = PatternFill("solid", fgColor="EEF2FF")

    # Transactions sheet
    ws = wb.active
    ws.title = "Transactions"
    headers = ["Date", "Type", "Amount (INR)", "Description", "Category",
               "Subcategory", "Account", "Payment Method", "Notes",
               "Is Recurring", "Is Essential", "Transfer Group ID",
               "Transfer To Account"]
    ws.append(headers)
    for c in ws[1]:
        c.font = bold; c.fill = fill

    for t in query.order_by(Transaction.transaction_date, Transaction.id).yield_per(500):
        ws.append([
            t.transaction_date.isoformat(),
            t.transaction_type,
            float(paise_to_rupees(t.amount_paise)),
            _safe(t.description),
            t.category.name if t.category else "",
            _safe(t.subcategory or ""),
            _safe(t.account or ""),
            _safe(t.payment_method or ""),
            _safe(t.notes or ""),
            t.is_recurring,
            t.is_essential,
            _safe(t.transfer_group_id or ""),
            _safe(t.transfer_to_account or ""),
        ])
    for col in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col)].width = 20

    # Summary sheet
    ws2 = wb.create_sheet("Summary")
    ws2.append(["Metric", "Value"])
    for c in ws2[1]:
        c.font = bold; c.fill = fill
    rows = [
        ("Total Expenses", format_inr(totals["expense_paise"])),
        ("Total Income", format_inr(totals["income_paise"])),
        ("Net Cash Flow", format_inr(totals["net_paise"])),
        ("Transaction Count", totals["total_count"]),
        ("Average Expense", format_inr(totals["avg_expense_paise"])),
    ]
    if filters_meta:
        rows.append(("Filter Period Start", filters_meta.get("start") or "—"))
        rows.append(("Filter Period End", filters_meta.get("end") or "—"))
    for r in rows:
        ws2.append(list(r))
    ws2.column_dimensions["A"].width = 26
    ws2.column_dimensions["B"].width = 24

    # Category sheet
    ws3 = wb.create_sheet("Category Breakdown")
    ws3.append(["Category", "Total (INR)", "Transactions", "Average (INR)", "Percent"])
    for c in ws3[1]:
        c.font = bold; c.fill = fill
    for row in breakdown:
        ws3.append([
            _safe(row["name"]),
            float(paise_to_rupees(row["total_paise"])),
            row["count"],
            float(paise_to_rupees(row["avg_paise"])),
            row["pct"],
        ])
    for col in "ABCDE":
        ws3.column_dimensions[col].width = 20

    if budgets:
        ws4 = wb.create_sheet("Budgets")
        ws4.append(["Category", "Budget (INR)", "Spent (INR)", "Remaining (INR)", "Utilization %"])
        for c in ws4[1]:
            c.font = bold; c.fill = fill
        for b in budgets:
            ws4.append([
                _safe(b["name"]),
                float(paise_to_rupees(b["budget_paise"])),
                float(paise_to_rupees(b["spent_paise"])),
                float(paise_to_rupees(b["budget_paise"] - b["spent_paise"])),
                b["pct"],
            ])
        for col in "ABCDE":
            ws4.column_dimensions[col].width = 20

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def build_excel_with_meta(query, breakdown, totals, filters_meta=None):
    return build_excel(query, breakdown, totals, filters_meta)