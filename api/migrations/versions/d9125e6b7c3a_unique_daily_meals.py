"""Limit standard meals to one per day while allowing multiple snacks.

Revision ID: d9125e6b7c3a
Revises: a41c9e72b8d5
Create Date: 2026-11-10
"""
from alembic import op
import sqlalchemy as sa


revision = "d9125e6b7c3a"
down_revision = "a41c9e72b8d5"
branch_labels = None
depends_on = None


def upgrade():
    for meal_type in ("breakfast", "lunch", "dinner"):
        op.create_index(
            f"uq_meal_{meal_type}_per_day",
            "meal",
            ["day_date"],
            unique=True,
            sqlite_where=sa.text(f"meal_type = '{meal_type}'"),
        )


def downgrade():
    for meal_type in ("breakfast", "lunch", "dinner"):
        op.drop_index(f"uq_meal_{meal_type}_per_day", table_name="meal")
