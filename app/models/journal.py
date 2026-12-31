from ..extensions import db
from ..utils.clock import utcnow_naive


class JournalEntry(db.Model):
    __tablename__ = "journal_entries"

    id = db.Column(db.Integer, primary_key=True)
    entry_date = db.Column(db.Date, nullable=False, index=True)
    title = db.Column(db.String(200))
    body = db.Column(db.Text, nullable=False)
    mood = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive, onupdate=utcnow_naive)
