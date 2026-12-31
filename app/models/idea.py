from ..extensions import db
from ..utils.clock import utcnow_naive


class Idea(db.Model):
    __tablename__ = "ideas"

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=True, index=True)
    converted_task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=True)
    converted_project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(40), nullable=False, default="other", server_default="other")
    status = db.Column(db.String(16), nullable=False, default="new", server_default="new", index=True)
    priority = db.Column(db.String(16), nullable=False, default="medium", server_default="medium")
    estimated_effort_minutes = db.Column(db.Integer)
    captured_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    notes = db.Column(db.Text)

    goal = db.relationship("Goal", backref="ideas")
    converted_task = db.relationship("Task", foreign_keys=[converted_task_id])
    converted_project = db.relationship("Project", foreign_keys=[converted_project_id])
