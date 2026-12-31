from ..extensions import db
from ..utils.clock import utcnow_naive


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    parent_task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=True, index=True)
    goal_id = db.Column(db.Integer, db.ForeignKey("goals.id"), nullable=True, index=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(40), nullable=False, default="personal", server_default="personal")
    priority = db.Column(db.String(16), nullable=False, default="medium", server_default="medium")
    status = db.Column(db.String(16), nullable=False, default="inbox", server_default="inbox", index=True)
    start_date = db.Column(db.Date)
    due_date = db.Column(db.Date, index=True)
    estimated_minutes = db.Column(db.Integer)
    actual_minutes = db.Column(db.Integer)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive, onupdate=utcnow_naive)

    parent = db.relationship("Task", remote_side=[id], backref="subtasks")
    goal = db.relationship("Goal", backref="tasks")
    project = db.relationship("Project", backref="tasks")


class TaskDependency(db.Model):
    __tablename__ = "task_dependencies"

    task_id = db.Column(
        db.Integer, db.ForeignKey("tasks.id"), primary_key=True, nullable=False
    )
    depends_on_id = db.Column(
        db.Integer, db.ForeignKey("tasks.id"), primary_key=True, nullable=False
    )
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    __table_args__ = (
        db.CheckConstraint("task_id != depends_on_id", name="ck_task_dependency_not_self"),
    )


class TaskChange(db.Model):
    __tablename__ = "task_changes"

    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey("tasks.id"), nullable=False, index=True)
    change_type = db.Column(db.String(24), nullable=False)
    old_values = db.Column(db.Text, nullable=False)
    new_values = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow_naive)

    task = db.relationship("Task", backref="change_history")
