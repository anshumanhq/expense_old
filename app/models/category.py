from datetime import datetime
from ..extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    type = db.Column(db.String(16), nullable=False, default="expense")  # expense|income|transfer
    color = db.Column(db.String(16), default="#6366f1")
    icon = db.Column(db.String(32), default="tag")
    subcategories = db.Column(db.String(512), default="")  # comma-separated
    is_default = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def subs(self):
        return [s.strip() for s in (self.subcategories or "").split(",") if s.strip()]

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "color": self.color,
            "icon": self.icon,
            "subcategories": self.subs(),
        }