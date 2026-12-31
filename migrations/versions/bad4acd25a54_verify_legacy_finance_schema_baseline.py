"""Verify an existing finance schema or create it for a fresh installation."""
from alembic import op
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
import sqlalchemy as sa


revision = "bad4acd25a54"
down_revision = None
branch_labels = None
depends_on = None

LEGACY_TABLES = {"categories", "transactions", "budgets", "app_settings"}

legacy_metadata = sa.MetaData()
categories = sa.Table(
    "categories",
    legacy_metadata,
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("name", sa.String(length=80), nullable=False, unique=True),
    sa.Column("type", sa.String(length=16), nullable=False),
    sa.Column("color", sa.String(length=16)),
    sa.Column("icon", sa.String(length=32)),
    sa.Column("subcategories", sa.String(length=512)),
    sa.Column("is_default", sa.Boolean()),
    sa.Column("created_at", sa.DateTime(), nullable=False),
)
transactions = sa.Table(
    "transactions",
    legacy_metadata,
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("transaction_date", sa.Date(), nullable=False),
    sa.Column("amount_paise", sa.BigInteger(), nullable=False),
    sa.Column("transaction_type", sa.String(length=16), nullable=False),
    sa.Column("description", sa.String(length=500), nullable=False),
    sa.Column("normalized_description", sa.String(length=500)),
    sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id")),
    sa.Column("subcategory", sa.String(length=80)),
    sa.Column("account", sa.String(length=80)),
    sa.Column("payment_method", sa.String(length=40)),
    sa.Column("notes", sa.Text()),
    sa.Column("ai_suggested_category_id", sa.Integer(), sa.ForeignKey("categories.id")),
    sa.Column("ai_confidence", sa.Float()),
    sa.Column("category_confirmed", sa.Boolean()),
    sa.Column("is_recurring", sa.Boolean()),
    sa.Column("is_essential", sa.Boolean()),
    sa.Column("transfer_group_id", sa.String(length=64)),
    sa.Column("transfer_to_account", sa.String(length=80)),
    sa.Column("created_at", sa.DateTime(), nullable=False),
    sa.Column("updated_at", sa.DateTime(), nullable=False),
    sa.Column("deleted_at", sa.DateTime()),
)
sa.Index("ix_transactions_transaction_date", transactions.c.transaction_date)
sa.Index("ix_transactions_transaction_type", transactions.c.transaction_type)
sa.Index("ix_transactions_category_id", transactions.c.category_id)
sa.Index("ix_transactions_transfer_group_id", transactions.c.transfer_group_id)
sa.Index("ix_transactions_deleted_at", transactions.c.deleted_at)
sa.Index("ix_tx_date_type", transactions.c.transaction_date, transactions.c.transaction_type)
sa.Index("ix_tx_type_amount", transactions.c.transaction_type, transactions.c.amount_paise)
budgets = sa.Table(
    "budgets",
    legacy_metadata,
    sa.Column("id", sa.Integer(), primary_key=True),
    sa.Column("category_id", sa.Integer(), sa.ForeignKey("categories.id")),
    sa.Column("year", sa.Integer(), nullable=False),
    sa.Column("month", sa.Integer(), nullable=False),
    sa.Column("amount_paise", sa.BigInteger(), nullable=False),
    sa.Column("created_at", sa.DateTime(), nullable=False),
    sa.UniqueConstraint("category_id", "year", "month", name="uq_budget_cat_ym"),
)
app_settings = sa.Table(
    "app_settings",
    legacy_metadata,
    sa.Column("key", sa.String(length=80), primary_key=True),
    sa.Column("value", sa.Text()),
)


def upgrade():
    connection = op.get_bind()
    existing = set(sa.inspect(connection).get_table_names())
    present = existing & LEGACY_TABLES
    if not present:
        legacy_metadata.create_all(connection)
        return
    if present != LEGACY_TABLES:
        missing = ", ".join(sorted(LEGACY_TABLES - present))
        raise RuntimeError(
            f"Legacy finance schema is partial; missing tables: {missing}. "
            "No baseline was recorded."
        )

    def include_legacy_objects(obj, name, object_type, reflected, compare_to):
        if object_type == "table":
            return name in LEGACY_TABLES
        table = getattr(obj, "table", None)
        return table is None or table.name in LEGACY_TABLES

    context = MigrationContext.configure(
        connection,
        opts={"compare_type": True, "include_object": include_legacy_objects},
    )
    differences = compare_metadata(context, legacy_metadata)
    if differences:
        raise RuntimeError(
            "Existing finance schema does not match the verified legacy baseline; "
            "no baseline was recorded. Inspect the database and create a tailored migration."
        )


def downgrade():
    # The baseline makes no changes to existing legacy tables.
    pass
