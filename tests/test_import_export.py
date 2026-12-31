from datetime import date
from io import BytesIO

import pytest
from sqlalchemy.exc import IntegrityError
from app.services import export_service, import_service


def test_csv_import_parsing():
    text = "date,description,amount,type\n2026-10-05,Tea,20,debit\n2026-10-06,Salary,50000,credit\n"
    headers, rows, errors = import_service.preview_rows(text)
    assert not errors
    assert len(rows) == 2
    assert rows[0]["amount_paise"] == 2000
    assert rows[1]["transaction_type"] == "credit"


def test_csv_import_invalid_row():
    text = "date,description,amount\nbad,Tea,20\n"
    _, rows, errors = import_service.preview_rows(text)
    assert rows == []
    assert errors


def test_csv_round_trip_fields_and_type_validation():
    text = (
        "date,description,amount,type,account,subcategory,is_recurring,"
        "is_essential,transfer_group_id,transfer_to_account\n"
        "2026-10-05,Move funds,20,transfer,Checking,Internal,true,false,"
        "group-1,Savings\n"
    )
    _, rows, errors = import_service.preview_rows(text)
    assert not errors
    assert rows[0]["transaction_type"] == "transfer"
    assert rows[0]["account"] == "Checking"
    assert rows[0]["subcategory"] == "Internal"
    assert rows[0]["is_recurring"] is True
    assert rows[0]["is_essential"] is False
    assert rows[0]["transfer_group_id"] == "group-1"
    assert rows[0]["transfer_to_account"] == "Savings"

    _, invalid_rows, errors = import_service.preview_rows(
        "date,description,amount,type\n2026-10-05,Thing,20,refund\n"
    )
    assert invalid_rows == []
    assert "Invalid transaction type" in errors[0]


def test_formula_injection_neutralized():
    assert export_service._safe("=SUM(1,1)").startswith("'=")
    assert export_service._safe("+1").startswith("'+")
    assert export_service._safe("normal") == "normal"


def test_money_conversion_rejects_non_finite_and_out_of_range_values():
    from app.utils.money import to_paise

    for amount in ("NaN", "Infinity", "1e100"):
        with pytest.raises(ValueError):
            to_paise(amount)


def test_import_rolls_back_all_rows_on_database_error(app):
    with app.app_context():
        rows = [
            {
                "date": date(2026, 10, 5),
                "description": "valid row",
                "amount_paise": 1000,
                "transaction_type": "debit",
            },
            {
                "date": date(2026, 10, 6),
                "description": "invalid row",
                "amount_paise": None,
                "transaction_type": "debit",
            },
        ]

        with pytest.raises(IntegrityError):
            import_service.commit_import(rows, skip_duplicates=False)

        from app.models import Transaction
        assert Transaction.query.count() == 0


def test_confirmed_csv_with_invalid_rows_imports_nothing(client, app):
    csv_data = b"date,description,amount\n2026-10-05,Valid,10\nbad,Invalid,20\n"
    response = client.post(
        "/io/import",
        data={"confirm": "1", "file": (BytesIO(csv_data), "transactions.csv")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    assert b"No rows were imported" in response.data

    from app.models import Transaction
    with app.app_context():
        assert Transaction.query.count() == 0