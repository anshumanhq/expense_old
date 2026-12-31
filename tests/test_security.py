def test_csrf_required_on_post(app):
    app.config["WTF_CSRF_ENABLED"] = True
    client = app.test_client()
    r = client.post("/transactions/new", data={"date": "2026-10-05"})
    assert r.status_code == 400


def test_404_page(app):
    client = app.test_client()
    r = client.get("/nonexistent")
    assert r.status_code == 404


def test_api_totals_returns_error_on_bad_filter(app):
    client = app.test_client()
    r = client.get("/api/totals?min_amount=500&max_amount=100&period=this_month")
    assert r.status_code == 400