from ..extensions import db
from ..utils.clock import utcnow_naive


class Goal(db.Model):
    __tablename__ = "goals"

    id = db.Column(db.Integer, primary_key=True)
    parent_goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(40), nullable=False, default="other", server_default="other")
    timeframe = db.Column(db.String(16), nullable=False, default="annual", server_default="annual")
    status = db.Column(db.String(16), nullable=False, default="draft", server_default="draft", index=True)
    priority = db.Column(db.String(16), nullable=False, default="medium", server_default="medium")
    progress = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    start_date = db.Column(db.Date)
    target_date = db.Column(db.Date)
    success_criteria = db.Column(db.Text)
    motivation = db.Column(db.Text)
    is_locked = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive, onupdate=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("progress >= 0 AND progress <= 100", name="ck_goals_progress_range"),
    )

    parent = db.relationship("Goal", remote_side=[id], backref="child_goals")


class GoalChange(db.Model):
    __tablename__ = "goal_changes"

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=False, index=True)
    change_type = db.Column(db.String(24), nullable=False)
    old_values = db.Column(db.Text, nullable=False)
    new_values = db.Column(db.Text, nullable=False)
    reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    goal = db.relationship("Goal", backref="change_history")
