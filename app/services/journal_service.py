from datetime import date

from ..extensions import db
from ..models import JournalEntry


def create_entry(form):
    body = (form.get("body") or "").strip()
    if not body:
        raise ValueError("Journal entry cannot be empty.")
    entry_date = form.get("entry_date")
    try:
        entry_date = date.fromisoformat(entry_date)
    except (TypeError, ValueError):
        raise ValueError("A valid journal date is required.") from None
    title = (form.get("title") or "").strip() or None
    if title and len(title) > 200:
        raise ValueError("Journal title must be 200 characters or fewer.")
    entry = JournalEntry(
        entry_date=entry_date,
        title=title,
        body=body,
        mood=(form.get("mood") or "").strip() or None,
    )
    db.session.add(entry)
    return entry
