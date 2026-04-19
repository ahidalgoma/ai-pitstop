"""create p0 persistence tables

Revision ID: 0001_p0_base
Revises: 
Create Date: 2026-04-19 00:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

from pitstop_ai_orchestrator.core.config import get_settings

# revision identifiers, used by Alembic.
revision = "0001_p0_base"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    settings = get_settings()
    schema = settings.db_schema
    bind = op.get_bind()
    bind.execute(sa.text(f'CREATE SCHEMA IF NOT EXISTS "{schema}"'))

    op.create_table(
        "audit_events",
        sa.Column("event_id", sa.Uuid(), nullable=False),
        sa.Column("conversation_id", sa.String(length=255), nullable=False),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("user_role", sa.String(length=64), nullable=True),
        sa.Column("plan_id", sa.String(length=36), nullable=True),
        sa.Column("tool_name", sa.String(length=128), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.PrimaryKeyConstraint("event_id"),
        schema=schema,
    )
    op.create_index("ix_audit_events_conversation_id", "audit_events", ["conversation_id"], unique=False, schema=schema)
    op.create_index("ix_audit_events_event_type", "audit_events", ["event_type"], unique=False, schema=schema)
    op.create_index("ix_audit_events_plan_id", "audit_events", ["plan_id"], unique=False, schema=schema)

    op.create_table(
        "execution_plans",
        sa.Column("plan_id", sa.Uuid(), nullable=False),
        sa.Column("conversation_id", sa.String(length=255), nullable=False),
        sa.Column("user_role", sa.String(length=64), nullable=False),
        sa.Column("goal", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("plan_payload", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("requires_confirmation", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("executed_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("plan_id"),
        schema=schema,
    )
    op.create_index("ix_execution_plans_conversation_id", "execution_plans", ["conversation_id"], unique=False, schema=schema)
    op.create_index("ix_execution_plans_status", "execution_plans", ["status"], unique=False, schema=schema)

    op.create_table(
        "plan_approvals",
        sa.Column("approval_id", sa.Uuid(), nullable=False),
        sa.Column("plan_id", sa.Uuid(), nullable=False),
        sa.Column("approved", sa.Boolean(), nullable=False),
        sa.Column("approver", sa.String(length=255), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint(["plan_id"], [f"{schema}.execution_plans.plan_id"]),
        sa.PrimaryKeyConstraint("approval_id"),
        schema=schema,
    )
    op.create_index("ix_plan_approvals_plan_id", "plan_approvals", ["plan_id"], unique=False, schema=schema)

    op.create_table(
        "session_memory",
        sa.Column("conversation_id", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("facts", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.PrimaryKeyConstraint("conversation_id"),
        schema=schema,
    )


def downgrade() -> None:
    schema = get_settings().db_schema

    op.drop_table("session_memory", schema=schema)
    op.drop_index("ix_plan_approvals_plan_id", table_name="plan_approvals", schema=schema)
    op.drop_table("plan_approvals", schema=schema)
    op.drop_index("ix_execution_plans_status", table_name="execution_plans", schema=schema)
    op.drop_index("ix_execution_plans_conversation_id", table_name="execution_plans", schema=schema)
    op.drop_table("execution_plans", schema=schema)
    op.drop_index("ix_audit_events_plan_id", table_name="audit_events", schema=schema)
    op.drop_index("ix_audit_events_event_type", table_name="audit_events", schema=schema)
    op.drop_index("ix_audit_events_conversation_id", table_name="audit_events", schema=schema)
    op.drop_table("audit_events", schema=schema)
