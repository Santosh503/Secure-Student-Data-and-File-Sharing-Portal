"""Add student file management tables

Revision ID: c8d6a4e1f2b7
Revises: b71e3d24a6c1
Create Date: 2026-12-13
"""

from alembic import op
import sqlalchemy as sa


revision = "c8d6a4e1f2b7"
down_revision = "b71e3d24a6c1"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "file_folder",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["student_id"], ["student.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", "category", name="uq_file_folder_student_category"),
        sa.CheckConstraint(
            "category IN ('sensitive', 'academic')",
            name="valid_file_folder_category",
        ),
    )
    op.create_index(
        "ix_file_folder_student_id",
        "file_folder",
        ["student_id"],
        unique=False,
    )

    op.create_table(
        "file_asset",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("owner_student_id", sa.Integer(), nullable=False),
        sa.Column("folder_id", sa.Integer(), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False),
        sa.Column("stored_filename", sa.String(length=255), nullable=False),
        sa.Column("extension", sa.String(length=20), nullable=False),
        sa.Column("mime_type", sa.String(length=255), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("protection_preference", sa.String(length=32), nullable=False),
        sa.Column("is_encrypted", sa.Boolean(), nullable=False),
        sa.Column("encryption_algorithm", sa.String(length=64), nullable=True),
        sa.Column("relative_storage_path", sa.String(length=500), nullable=False),
        sa.Column("uploaded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["folder_id"], ["file_folder.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["owner_student_id"], ["student.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint(
            "category IN ('sensitive', 'academic')",
            name="valid_file_asset_category",
        ),
        sa.CheckConstraint(
            "protection_preference IN ('normal', 'encrypted_requested', 'future_encrypted')",
            name="valid_file_asset_protection",
        ),
        sa.CheckConstraint(
            "is_encrypted IN (true, false)",
            name="valid_file_asset_encrypted_status",
        ),
    )
    op.create_index(
        "ix_file_asset_owner_student_id",
        "file_asset",
        ["owner_student_id"],
        unique=False,
    )
    op.create_index(
        "ix_file_asset_folder_id",
        "file_asset",
        ["folder_id"],
        unique=False,
    )


def downgrade():
    op.drop_index("ix_file_asset_folder_id", table_name="file_asset")
    op.drop_index("ix_file_asset_owner_student_id", table_name="file_asset")
    op.drop_table("file_asset")
    op.drop_index("ix_file_folder_student_id", table_name="file_folder")
    op.drop_table("file_folder")
