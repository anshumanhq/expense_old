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


def test_formula_injection_neutralized():
    assert export_service._safe("=SUM(1,1)").startswith("'=")
    assert export_service._safe("+1").startswith("'+")
    assert export_service._safe("normal") == "normal"