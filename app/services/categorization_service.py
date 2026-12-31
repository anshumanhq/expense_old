import json
import re
import requests
from flask import current_app
from ..extensions import db
from ..models import Category


DEFAULT_CATEGORIES = [
    # (name, type, icon, color, subcategories)
    ("Housing and Rent", "expense", "home", "#ef4444", "Rent,Maintenance"),
    ("Food and Groceries", "expense", "shopping-bag", "#f97316", "Groceries,Vegetables,Dairy"),
    ("Eating Out and Snacks", "expense", "coffee", "#f59e0b", "Restaurant,Snacks,Tea"),
    ("Transport and Travel", "expense", "truck", "#eab308", "Bus,Auto,Train,Fuel"),
    ("Education and Stationery", "expense", "book", "#84cc16", "Books,Printing,Fees"),
    ("Utilities and Electricity", "expense", "zap", "#10b981", "Electricity,Water,Internet"),
    ("Cooking Fuel", "expense", "flame", "#14b8a6", "LPG,Firewood"),
    ("Personal Care", "expense", "heart", "#06b6d4", "Grooming,Medical"),
    ("Household Supplies", "expense", "home", "#3b82f6", "Cleaning,Utensils"),
    ("Health and Medicines", "expense", "activity", "#6366f1", "Medicine,Doctor"),
    ("Shopping", "expense", "shopping-cart", "#8b5cf6", "Clothing,Electronics"),
    ("Entertainment", "expense", "film", "#a855f7", "Movies,Subscriptions"),
    ("Bank Fees and Charges", "expense", "credit-card", "#ec4899", "Fees,Interest"),
    ("Gifts and Donations", "expense", "gift", "#f43f5e", "Gift,Charity"),
    ("Other Expenses", "expense", "more-horizontal", "#64748b", ""),
    ("Salary", "income", "briefcase", "#22c55e", ""),
    ("Scholarship", "income", "award", "#16a34a", ""),
    ("Family Support", "income", "users", "#15803d", ""),
    ("Refunds", "income", "rotate-ccw", "#059669", ""),
    ("Interest", "income", "trending-up", "#047857", ""),
    ("Other Income", "income", "plus", "#065f46", ""),
    ("Internal Transfer", "transfer", "repeat", "#475569", ""),
    ("Cash Withdrawal", "transfer", "arrow-down-circle", "#334155", ""),
    ("Cash Deposit", "transfer", "arrow-up-circle", "#1e293b", ""),
]


def seed_default_categories():
    if Category.query.count() > 0:
        return
    for name, t, icon, color, subs in DEFAULT_CATEGORIES:
        db.session.add(Category(
            name=name, type=t, icon=icon, color=color,
            subcategories=subs, is_default=True,
        ))
    db.session.commit()


class CategorizationService:
    def __init__(self):
        cfg = current_app.config
        self.api_key = cfg.get("OPENROUTER_API_KEY", "")
        self.model = cfg.get("OPENROUTER_MODEL", "openai/gpt-4o-mini")
        self.base_url = cfg.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
        self.enabled = cfg.get("AI_ENABLED", True) and bool(self.api_key)
        self.timeout = cfg.get("AI_TIMEOUT", 15)

    def is_available(self):
        return self.enabled

    def suggest(self, description, transaction_type=None):
        """Return suggestion dict or None. Never raises for API issues."""
        if not description or not self.enabled:
            return None
        categories = Category.query.all()
        cat_by_name = {c.name: c for c in categories}
        names = ", ".join(f"{c.name}" for c in categories)
        prompt = (
            "You are a financial transaction categorizer for an Indian user. "
            "Respond ONLY with valid JSON matching this schema: "
            '{"suggested_type": "debit|credit|transfer", '
            '"category": "<one of the provided categories>", '
            '"subcategory": "<optional>", '
            '"confidence": <0..1>, "reason": "<short>"}. '
            f"Available categories: {names}. "
            f"Transaction description: {description!r}. "
            f"User-declared type (may be omitted): {transaction_type!r}."
        )
        try:
            r = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:5000",
                    "X-Title": "Expense Tracker",
                },
                json={
                    "model": self.model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "response_format": {"type": "json_object"},
                },
                timeout=self.timeout,
            )
            if r.status_code >= 500 or r.status_code == 429:
                return {"error": f"AI service returned {r.status_code}", "suggestion": None}
            if not r.ok:
                return {"error": f"AI error {r.status_code}: {r.text[:120]}", "suggestion": None}
            data = r.json()
            content = data["choices"][0]["message"]["content"]
            payload = json.loads(content)
        except requests.Timeout:
            return {"error": "AI request timed out", "suggestion": None}
        except (requests.RequestException, KeyError, ValueError) as e:
            return {"error": f"AI response invalid: {e}", "suggestion": None}

        cat_name = payload.get("category")
        cat = cat_by_name.get(cat_name)
        confidence = payload.get("confidence")
        try:
            confidence = float(confidence)
        except (TypeError, ValueError):
            confidence = None

        if not cat or confidence is None or confidence < 0.55:
            return {"error": "Low confidence", "suggestion": None}

        return {
            "suggestion": {
                "category_id": cat.id,
                "category_name": cat.name,
                "category_type": cat.type,
                "subcategory": payload.get("subcategory"),
                "confidence": confidence,
                "reason": payload.get("reason", ""),
                "suggested_type": payload.get("suggested_type"),
            }
        }

    def ask(self, question, aggregates, sample_transactions=None):
        """Natural-language AI insights. Aggregates are backend-calculated."""
        if not self.enabled:
            return {"error": "AI is not configured. Set OPENROUTER_API_KEY in .env."}
        payload = {
            "question": question,
            "aggregates": aggregates,
            "transactions_sample": sample_transactions or [],
        }
        system = (
            "You are a financial analysis assistant. You ONLY use the numerical aggregates "
            "and (optionally) the small sample of transactions provided. Never invent "
            "transactions, amounts, or historical data. Distinguish facts from estimates "
            "and recommendations. If the data is insufficient, say so plainly. Respond in "
            "concise prose with bullet points. Do not output JSON here."
        )
        try:
            r = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": json.dumps(payload, default=str)},
                    ],
                    "temperature": 0.2,
                },
                timeout=self.timeout,
            )
            if not r.ok:
                return {"error": f"AI error {r.status_code}"}
            return {"answer": r.json()["choices"][0]["message"]["content"]}
        except requests.Timeout:
            return {"error": "AI request timed out"}
        except Exception as e:
            return {"error": f"AI failure: {e}"}