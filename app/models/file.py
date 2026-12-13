import uuid
from datetime import datetime, timezone

from app.extensions import db


class FileFolder(db.Model):
    __tablename__ = "file_folder"

    CATEGORY_SENSITIVE = "sensitive"
    CATEGORY_ACADEMIC = "academic"
    CATEGORIES = (CATEGORY_SENSITIVE, CATEGORY_ACADEMIC)

    __table_args__ = (
        db.UniqueConstraint("student_id", "category", name="uq_file_folder_student_category"),
        db.CheckConstraint(
            "category IN ('sensitive', 'academic')",
            name="valid_file_folder_category",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    student = db.relationship("Student", back_populates="file_folders")
    files = db.relationship(
        "FileAsset",
        back_populates="folder",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class FileAsset(db.Model):
    __tablename__ = "file_asset"

    PREFERENCE_NORMAL = "normal"
    PREFERENCE_ENCRYPTED_REQUESTED = "encrypted_requested"
    PREFERENCE_FUTURE_ENCRYPTED = "future_encrypted"

    __table_args__ = (
        db.CheckConstraint(
            "category IN ('sensitive', 'academic')",
            name="valid_file_asset_category",
        ),
        db.CheckConstraint(
            "protection_preference IN ('normal', 'encrypted_requested', 'future_encrypted')",
            name="valid_file_asset_protection",
        ),
        db.CheckConstraint(
            "is_encrypted IN (true, false)",
            name="valid_file_asset_encrypted_status",
        ),
    )

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    owner_student_id = db.Column(
        db.Integer,
        db.ForeignKey("student.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    folder_id = db.Column(
        db.Integer,
        db.ForeignKey("file_folder.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    display_name = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False)
    extension = db.Column(db.String(20), nullable=False, default="")
    mime_type = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    category = db.Column(db.String(20), nullable=False)
    protection_preference = db.Column(db.String(32), nullable=False)
    is_encrypted = db.Column(db.Boolean, nullable=False, default=False)
    encryption_algorithm = db.Column(db.String(64), nullable=True)
    relative_storage_path = db.Column(db.String(500), nullable=False)
    uploaded_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    owner = db.relationship("Student", back_populates="file_assets")
    folder = db.relationship("FileFolder", back_populates="files")
