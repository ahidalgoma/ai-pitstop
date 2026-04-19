"""add stage 2 approval snapshot fields

Revision ID: 0002_stage2_approval_snapshot
Revises: 0001_p0_base
Create Date: 2026-04-19 00:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

from pitstop_ai_orchestrator.core.config import get_settings

# revision identifiers, used by Alembic.
revision = "0002_stage2_approval_snapshot"
down_revision = "0001_p0_base"
branch_labels = None
depends_on = None


def upgrade() -> None:
    schema = get_settings().db_schema

    op.add_column("execution_plans", sa.Column("approved_plan_payload", sa.JSON(), nullable=True), schema=schema)
    op.add_column("execution_plans", sa.Column("required_approval_role", sa.String(length=64), nullable=True), schema=schema)
    op.add_column("plan_approvals", sa.Column("approver_role", sa.String(length=64), nullable=True), schema=schema)


def downgrade() -> None:
    schema = get_settings().db_schema

    op.drop_column("plan_approvals", "approver_role", schema=schema)
    op.drop_column("execution_plans", "required_approval_role", schema=schema)
    op.drop_column("execution_plans", "approved_plan_payload", schema=schema)
