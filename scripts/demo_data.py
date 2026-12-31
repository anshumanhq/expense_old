"""Insert demo data. Use explicitly: python scripts/demo_data.py"""
from datetime import date, timedelta
from random import choice, randint
from app import create_app
from app.extensions import db
from app.models import Transaction, Category

def main():
    app = create_app()
    with app.app_context():
        cats = Category.query.filter_by(type="expense").all()
        if not cats:
            print("No categories."); return
        if Transaction.query.count() > 0:
            print("Data exists. Skipping demo seeding."); return
        today = date.today()
        for i in range(30):
            d = today - timedelta(days=randint(0, 90))
            amt = randint(100, 5000) * 100
            db.session.add(Transaction(
                transaction_date=d, amount_paise=amt,
                transaction_type="debit", description=f"Demo purchase {i}",
                category_id=choice(cats).id, category_confirmed=True,
                payment_method=choice(["cash", "upi", "debit_card"]),
            ))
        for i in range(3):
            d = today - timedelta(days=randint(0, 60))
            db.session.add(Transaction(
                transaction_date=d, amount_paise=1000000 + i * 100000,
                transaction_type="credit", description=f"Salary month {i}",
                category_id=Category.query.filter_by(name="Salary").first().id,
                category_confirmed=True,
            ))
        db.session.commit()
        print("Demo data inserted.")

if __name__ == "__main__":
    main()