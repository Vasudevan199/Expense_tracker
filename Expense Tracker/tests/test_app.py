
import os
import sys
import pytest

# Allow `import app` to find src/app.py regardless of where pytest is run from
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from app import create_app  # noqa: E402


@pytest.fixture
def client(tmp_path):
    data_file = tmp_path / "expenses.json"
    app = create_app(data_file=str(data_file))
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def add_sample_expense(client, **overrides):
    payload = {
        "title": "Coffee",
        "amount": 4.5,
        "category": "Food",
        "date": "2026-07-31",
    }
    payload.update(overrides)
    return client.post("/expenses", json=payload)


# ----------------------------
# Add expense
# ----------------------------

def test_add_expense_success(client):
    resp = add_sample_expense(client)
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["title"] == "Coffee"
    assert body["amount"] == 4.5
    assert body["category"] == "Food"
    assert body["date"] == "2026-07-31"
    assert "id" in body and body["id"]


def test_add_expense_missing_title(client):
    resp = add_sample_expense(client, title="")
    assert resp.status_code == 400
    assert "title" in resp.get_json()["error"]


def test_add_expense_negative_amount(client):
    resp = add_sample_expense(client, amount=-5)
    assert resp.status_code == 400
    assert "amount" in resp.get_json()["error"]


def test_add_expense_invalid_amount_type(client):
    resp = add_sample_expense(client, amount="five")
    assert resp.status_code == 400


def test_add_expense_invalid_date(client):
    resp = add_sample_expense(client, date="31-07-2026")
    assert resp.status_code == 400
    assert "date" in resp.get_json()["error"]


def test_add_expense_missing_category(client):
    resp = add_sample_expense(client, category="")
    assert resp.status_code == 400


def test_add_expense_no_body(client):
    resp = client.post("/expenses")
    assert resp.status_code == 400


# ----------------------------
# View / filter expenses
# ----------------------------

def test_get_expenses_empty(client):
    resp = client.get("/expenses")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["count"] == 0
    assert body["expenses"] == []


def test_get_all_expenses(client):
    add_sample_expense(client, title="Coffee", category="Food")
    add_sample_expense(client, title="Bus ticket", category="Transport")
    resp = client.get("/expenses")
    body = resp.get_json()
    assert body["count"] == 2


def test_filter_expenses_by_category(client):
    add_sample_expense(client, title="Coffee", category="Food")
    add_sample_expense(client, title="Bus ticket", category="Transport")
    resp = client.get("/expenses?category=Food")
    body = resp.get_json()
    assert body["count"] == 1
    assert body["expenses"][0]["title"] == "Coffee"


def test_filter_expenses_by_category_case_insensitive(client):
    add_sample_expense(client, title="Coffee", category="Food")
    resp = client.get("/expenses?category=food")
    assert resp.get_json()["count"] == 1


def test_filter_expenses_by_unknown_category(client):
    add_sample_expense(client, title="Coffee", category="Food")
    resp = client.get("/expenses?category=Nonexistent")
    assert resp.get_json()["count"] == 0


# ----------------------------
# Totals
# ----------------------------

def test_total_overall(client):
    add_sample_expense(client, amount=10)
    add_sample_expense(client, amount=5.5)
    resp = client.get("/expenses/total")
    assert resp.get_json()["total"] == 15.5


def test_total_by_category_query_param(client):
    add_sample_expense(client, amount=10, category="Food")
    add_sample_expense(client, amount=2, category="Transport")
    resp = client.get("/expenses/total?category=Food")
    assert resp.get_json()["total"] == 10


def test_total_grouped_by_category(client):
    add_sample_expense(client, amount=10, category="Food")
    add_sample_expense(client, amount=5, category="Food")
    add_sample_expense(client, amount=2, category="Transport")
    resp = client.get("/expenses/total?group_by=category")
    totals = resp.get_json()["totals_by_category"]
    assert totals["Food"] == 15
    assert totals["Transport"] == 2


def test_total_with_no_expenses(client):
    resp = client.get("/expenses/total")
    assert resp.get_json()["total"] == 0


# ----------------------------
# Search
# ----------------------------

def test_search_by_title(client):
    add_sample_expense(client, title="Morning Coffee", category="Food")
    add_sample_expense(client, title="Bus ticket", category="Transport")
    resp = client.get("/expenses/search?q=coffee")
    body = resp.get_json()
    assert body["count"] == 1
    assert body["expenses"][0]["title"] == "Morning Coffee"


def test_search_by_category(client):
    add_sample_expense(client, title="Bus ticket", category="Transport")
    resp = client.get("/expenses/search?q=transport")
    assert resp.get_json()["count"] == 1


def test_search_missing_query_param(client):
    resp = client.get("/expenses/search")
    assert resp.status_code == 400


def test_search_no_matches(client):
    add_sample_expense(client, title="Coffee")
    resp = client.get("/expenses/search?q=zzz")
    assert resp.get_json()["count"] == 0


# ----------------------------
# Delete
# ----------------------------

def test_delete_expense_success(client):
    created = add_sample_expense(client).get_json()
    resp = client.delete(f"/expenses/{created['id']}")
    assert resp.status_code == 200

    follow_up = client.get("/expenses")
    assert follow_up.get_json()["count"] == 0


def test_delete_expense_not_found(client):
    resp = client.delete("/expenses/does-not-exist")
    assert resp.status_code == 404


# ----------------------------
# Persistence
# ----------------------------

def test_data_persists_to_json_file(client, tmp_path):
    add_sample_expense(client)
    data_file = tmp_path / "expenses.json"
    assert data_file.exists()


def test_unknown_route_returns_404(client):
    resp = client.get("/does-not-exist")
    assert resp.status_code == 404
