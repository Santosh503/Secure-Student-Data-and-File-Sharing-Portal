from pathlib import Path
import re
import shutil
import uuid

from flask import current_app

from app.extensions import db
from app.models.file import FileAsset, FileFolder


CATEGORY_NAMES = {
    FileFolder.CATEGORY_SENSITIVE: "Sensitive Files",
    FileFolder.CATEGORY_ACADEMIC: "Academic Files",
}
CATEGORY_DIRECTORIES = {
    FileFolder.CATEGORY_SENSITIVE: "sensitive_files",
    FileFolder.CATEGORY_ACADEMIC: "academic_files",
}


def student_directory_name(student):
    slug = re.sub(r"[^a-z0-9]+", "-", student.first_name.strip().lower()).strip("-")
    if not slug:
        slug = f"student-{student.id}"

    from app.models.student import Student

    siblings = db.session.execute(
        db.select(Student).where(
            Student.id != student.id,
            db.func.lower(Student.first_name) == student.first_name.strip().lower(),
        )
    ).scalars().all()
    if siblings:
        slug = f"{slug}-{student.id}"
    return slug


def student_storage_directory(student):
    storage_root = Path(current_app.config["STORAGE_ROOT"]).resolve()
    return storage_root / "students" / student_directory_name(student)


def ensure_student_storage(student):
    storage_root = Path(current_app.config["STORAGE_ROOT"]).resolve()
    students_directory = storage_root / "students"
    target_directory = student_storage_directory(student)

    if student.id:
        assets = db.session.execute(
            db.select(FileAsset).where(FileAsset.owner_student_id == student.id)
        ).scalars().all()
        legacy_roots = set()
        for asset in assets:
            relative = Path(asset.relative_storage_path)
            if len(relative.parts) >= 3 and relative.parts[0] == "students":
                legacy_roots.add(relative.parts[1])
        legacy_roots.add(f"student_{student.id}")

        for legacy_name in legacy_roots:
            legacy_directory = students_directory / legacy_name
            if legacy_directory.exists() and legacy_directory.resolve() != target_directory.resolve():
                if target_directory.exists():
                    for source in legacy_directory.iterdir():
                        destination = target_directory / source.name
                        if source.is_dir():
                            shutil.copytree(source, destination, dirs_exist_ok=True)
                        else:
                            shutil.copy2(source, destination)
                    shutil.rmtree(legacy_directory)
                else:
                    legacy_directory.rename(target_directory)

        for asset in assets:
            relative = Path(asset.relative_storage_path)
            if len(relative.parts) >= 3 and relative.parts[0] == "students":
                asset.relative_storage_path = (
                    Path("students") / student_directory_name(student) / Path(*relative.parts[2:])
                ).as_posix()

    for category in (FileFolder.CATEGORY_SENSITIVE, FileFolder.CATEGORY_ACADEMIC):
        (target_directory / CATEGORY_DIRECTORIES[category]).mkdir(parents=True, exist_ok=True)
    return target_directory


def remove_student_storage(student, directory=None):
    storage_root = Path(current_app.config["STORAGE_ROOT"]).resolve()
    students_directory = (storage_root / "students").resolve()
    directories = {
        directory or student_storage_directory(student),
        students_directory / f"student_{student.id}",
    }
    for directory in directories:
        resolved = directory.resolve()
        if students_directory not in resolved.parents:
            raise ValueError("Invalid student storage directory")
        if resolved.is_dir():
            shutil.rmtree(resolved)


def ensure_student_folders(student):
    ensure_student_storage(student)
    existing = {
        folder.category: folder
        for folder in FileFolder.query.filter_by(student_id=student.id).all()
    }
    for category in (FileFolder.CATEGORY_SENSITIVE, FileFolder.CATEGORY_ACADEMIC):
        if category not in existing:
            db.session.add(
                FileFolder(
                    student_id=student.id,
                    category=category,
                    name=CATEGORY_NAMES[category],
                )
            )
    db.session.flush()
    return {
        folder.category: folder
        for folder in FileFolder.query.filter_by(student_id=student.id).all()
    }


def get_category_directory(student, category):
    if category not in CATEGORY_DIRECTORIES:
        raise ValueError("Unsupported file category")
    directory = ensure_student_storage(student) / CATEGORY_DIRECTORIES[category]
    directory.resolve().mkdir(parents=True, exist_ok=True)
    return directory


def build_stored_filename(extension):
    suffix = extension.lower() if extension else ""
    return f"{uuid.uuid4().hex}{suffix}"


def get_asset_path(asset):
    storage_root = Path(current_app.config["STORAGE_ROOT"]).resolve()
    candidate = (storage_root / asset.relative_storage_path).resolve()
    if storage_root not in candidate.parents:
        raise ValueError("Invalid stored file path")
    return candidate
