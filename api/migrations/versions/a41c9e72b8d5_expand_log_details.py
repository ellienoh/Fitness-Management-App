"""Support editing sleep records and linking exercise moves.

Revision ID: a41c9e72b8d5
Revises: 15d659c519f6
Create Date: 2026-11-10
"""
from alembic import op
import sqlalchemy as sa


revision = "a41c9e72b8d5"
down_revision = "15d659c519f6"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "_sleep_new",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sleep_type", sa.String(length=12), nullable=False),
        sa.Column("day_date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.DateTime(), nullable=False),
        sa.Column("end_time", sa.DateTime(), nullable=False),
        sa.Column("sleep_quality", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["day_date"], ["daily_log.date"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.execute(
        """
        INSERT INTO _sleep_new
            (id, sleep_type, day_date, start_time, end_time, sleep_quality)
        SELECT ROW_NUMBER() OVER (ORDER BY start_time, id),
               sleep_type, day_date, start_time, end_time, sleep_quality
        FROM sleep
        """
    )
    op.drop_table("sleep")
    op.rename_table("_sleep_new", "sleep")

    op.create_table(
        "exercise_move_assignment",
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column("exercise_move_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["exercise_id"], ["exercise.id"]),
        sa.ForeignKeyConstraint(["exercise_move_id"], ["exercise__move.id"]),
        sa.PrimaryKeyConstraint("exercise_id", "exercise_move_id"),
    )


def downgrade():
    op.drop_table("exercise_move_assignment")

    op.create_table(
        "_sleep_old",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sleep_type", sa.String(length=12), nullable=False),
        sa.Column("day_date", sa.Date(), nullable=False),
        sa.Column("start_time", sa.DateTime(), nullable=False),
        sa.Column("end_time", sa.DateTime(), nullable=False),
        sa.Column("sleep_quality", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["day_date"], ["daily_log.date"]),
        sa.PrimaryKeyConstraint("id", "start_time"),
    )
    op.execute(
        """
        INSERT INTO _sleep_old
            (id, sleep_type, day_date, start_time, end_time, sleep_quality)
        SELECT id, sleep_type, day_date, start_time, end_time, sleep_quality
        FROM sleep
        """
    )
    op.drop_table("sleep")
    op.rename_table("_sleep_old", "sleep")
