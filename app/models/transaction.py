from datetime import datetime, date
from ..extensions import db


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    transaction_date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    amount_paise = db.Column(db.BigInteger, nullable=False)
    transaction_type = db.Column(db.String(16), nullable=False, index=True)  # debit|credit|transfer
    description = db.Column(db.String(500), nullable=False)
    normalized_description = db.Column(db.String(500))
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True, index=True)
    subcategory = db.Column(db.String(80))
    account = db.Column(db.String(80))
    payment_method = db.Column(db.String(40))
    notes = db.Column(db.Text)

    ai_suggested_category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=True)
    ai_confidence = db.Column(db.Float)
    category_confirmed = db.Column(db.Boolean, default=False)

    is_recurring = db.Column(db.Boolean, default=False)
    is_essential = db.Column(db.Boolean, default=True)

    transfer_group_id = db.Column(db.String(64), nullable=True, index=True)
    transfer_to_account = db.Column(db.String(80), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    deleted_at = db.Column(db.DateTime, nullable=True, index=True)

    category = db.relationship("Category", foreign_keys=[category_id])
    ai_suggested_category = db.relationship("Category", foreign_keys=[ai_suggested_category_id])

    __table_args__ = (
        db.Index("ix_tx_date_type", "transaction_date", "transaction_type"),
        db.Index("ix_tx_type_amount", "transaction_type", "amount_paise"),
    )

    @property
    def amount_rupees(self):
        from ..utils.money import paise_to_rupees
        return paise_to_rupees(self.amount_paise)

    def to_dict(self):
        return {
            "id": self.id,
            "date": self.transaction_date.isoformat(),
            "amount_paise": self.amount_paise,
            "amount": float(self.amount_rupees),
            "type": self.transaction_type,
            "description": self.description,
            "category": self.category.name if self.category else None,
            "subcategory": self.subcategory,
            "account": self.account,
            "payment_method": self.payment_method,
            "notes": self.notes,
        }