

from flask import Flask, request, jsonify
from datetime import datetime
import json
import os
import uuid


def is_valid_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def create_app(data_file="expenses.json"):
   
    app = Flask(__name__)
    app.config["DATA_FILE"] = data_file

    app.expenses = []

    def load_data():
        if os.path.exists(app.config["DATA_FILE"]):
            try:
                with open(app.config["DATA_FILE"], "r") as f:
                    app.expenses = json.load(f)
            except (json.JSONDecodeError, IOError):
                app.expenses = []

    def save_data():
        with open(app.config["DATA_FILE"], "w") as f:
            json.dump(app.expenses, f, indent=2)

    # ----------------------------
    # Routes
    # ----------------------------

    @app.route("/expenses", methods=["POST"])
    def add_expense():
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Request body must be valid JSON"}), 400

        title = data.get("title")
        amount = data.get("amount")
        category = data.get("category")
        date = data.get("date")

        if not title or not isinstance(title, str):
            return jsonify({"error": "'title' is required and must be a string"}), 400
        if amount is None or not isinstance(amount, (int, float)) or isinstance(amount, bool) or amount < 0:
            return jsonify({"error": "'amount' is required and must be a non-negative number"}), 400
        if not category or not isinstance(category, str):
            return jsonify({"error": "'category' is required and must be a string"}), 400
        if not date or not is_valid_date(date):
            return jsonify({"error": "'date' is required and must be in YYYY-MM-DD format"}), 400

        expense = {
            "id": str(uuid.uuid4()),
            "title": title,
            "amount": round(float(amount), 2),
            "category": category,
            "date": date,
        }

        app.expenses.append(expense)
        save_data()

        return jsonify(expense), 201

    @app.route("/expenses", methods=["GET"])
    def get_expenses():
        category = request.args.get("category")

        if category:
            filtered = [e for e in app.expenses if e["category"].lower() == category.lower()]
            return jsonify({"count": len(filtered), "expenses": filtered}), 200

        return jsonify({"count": len(app.expenses), "expenses": app.expenses}), 200

    @app.route("/expenses/total", methods=["GET"])
    def get_total():
        category = request.args.get("category")
        group_by = request.args.get("group_by")

        if group_by == "category":
            totals = {}
            for e in app.expenses:
                totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
            totals = {k: round(v, 2) for k, v in totals.items()}
            return jsonify({"totals_by_category": totals}), 200

        if category:
            total = sum(e["amount"] for e in app.expenses if e["category"].lower() == category.lower())
            return jsonify({"category": category, "total": round(total, 2)}), 200

        total = sum(e["amount"] for e in app.expenses)
        return jsonify({"total": round(total, 2)}), 200

    @app.route("/expenses/search", methods=["GET"])
    def search_expenses():
        query = request.args.get("q", "").strip().lower()

        if not query:
            return jsonify({"error": "Query parameter 'q' is required"}), 400

        results = [
            e for e in app.expenses
            if query in e["title"].lower() or query in e["category"].lower()
        ]

        return jsonify({"count": len(results), "expenses": results}), 200

    @app.route("/expenses/<expense_id>", methods=["DELETE"])
    def delete_expense(expense_id):
        original_len = len(app.expenses)
        app.expenses = [e for e in app.expenses if e["id"] != expense_id]

        if len(app.expenses) == original_len:
            return jsonify({"error": f"No expense found with id '{expense_id}'"}), 404

        save_data()
        return jsonify({"message": f"Expense '{expense_id}' deleted successfully"}), 200

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Route not found"}), 404

    load_data()
    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, port=5000)
