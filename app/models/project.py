from ..extensions import db
from ..utils.clock import utcnow_naive


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(40), nullable=False, default="other", server_default="other")
    status = db.Column(db.String(16), nullable=False, default="idea", server_default="idea", index=True)
    priority = db.Column(db.String(16), nullable=False, default="medium", server_default="medium")
    progress = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    start_date = db.Column(db.Date)
    target_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive, onupdate=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("progress >= 0 AND progress <= 100", name="ck_projects_progress_range"),
    )

    goal = db.relationship("Goal", backref="projects")


class ProjectMilestone(db.Model):
    __tablename__ = "project_milestones"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True
    )
    title = db.Column(db.String(200), nullable=False)
    due_date = db.Column(db.Date)
    is_completed = db.Column(db.Boolean, nullable=False, default=False, server_default=db.false())
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    project = db.relationship("Project", backref="milestones")


class ProjectChange(db.Model):
    __tablename__ = "project_changes"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(
        db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True
    )
    change_type = db.Column(db.String(24), nullable=False)
    old_values = db.Column(db.Text, nullable=False)
    new_values = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    project = db.relationship("Project", backref="change_history")
