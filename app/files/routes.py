from pathlib import Path
import mimetypes

from flask import abort, current_app, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename

from app.decorators import roles_required
from app.extensions import db
from app.files import files_bp
from app.files.storage import (
    CATEGORY_NAMES,
    build_stored_filename,
    ensure_student_folders,
    get_asset_path,
    get_category_directory,
)
from app.models import FileAsset, FileFolder, Student, User


def current_student():
    student = current_user.student_record
    if student is None:
        abort(404)
    return student


def authorize_asset(asset, allow_admin=True):
    if current_user.role == User.ROLE_STUDENT:
        if current_user.student_record is None or asset.owner_student_id != current_user.student_record.id:
            abort(404)
        return
    if allow_admin and current_user.role == User.ROLE_ADMIN:
        return
    abort(403)


def authorize_folder(student_id):
    if current_user.role == User.ROLE_STUDENT:
        if current_user.student_record is None or student_id != current_user.student_record.id:
            abort(404)
        return
    if current_user.role == User.ROLE_ADMIN:
        return
    abort(403)


def save_uploaded_file(student, category):
    uploaded = request.files.get("file")
    if uploaded is None or not uploaded.filename:
        raise ValueError("Choose a file to upload.")

    original_name = secure_filename(uploaded.filename)
    if not original_name:
        raise ValueError("The uploaded filename is not valid.")
    if len(original_name) > 255:
        original_name = original_name[:255]

    folders = ensure_student_folders(student)
    folder = folders[category]
    extension = Path(original_name).suffix[:20]
    mime_type = uploaded.mimetype or mimetypes.guess_type(original_name)[0] or "application/octet-stream"
    stored_filename = build_stored_filename(extension)
    directory = get_category_directory(student, category)
    physical_path = directory / stored_filename

    if category == FileFolder.CATEGORY_SENSITIVE:
        protection_preference = FileAsset.PREFERENCE_FUTURE_ENCRYPTED
    else:
        selected_preference = request.form.get("protection_preference", FileAsset.PREFERENCE_NORMAL)
        if selected_preference not in (
            FileAsset.PREFERENCE_NORMAL,
            FileAsset.PREFERENCE_ENCRYPTED_REQUESTED,
        ):
            selected_preference = FileAsset.PREFERENCE_NORMAL
        protection_preference = selected_preference

    uploaded.save(physical_path)
    asset = FileAsset(
        owner_student_id=student.id,
        folder_id=folder.id,
        display_name=original_name,
        stored_filename=stored_filename,
        extension=extension,
        mime_type=mime_type,
        file_size=physical_path.stat().st_size,
        category=category,
        protection_preference=protection_preference,
        is_encrypted=False,
        relative_storage_path=physical_path.resolve().relative_to(
            Path(current_app.config["STORAGE_ROOT"]).resolve()
        ).as_posix(),
    )
    db.session.add(asset)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        physical_path.unlink(missing_ok=True)
        raise
    return original_name


@files_bp.route("/")
@roles_required(User.ROLE_STUDENT)
def index():
    student = current_student()
    folders = ensure_student_folders(student)
    db.session.commit()
    for folder in folders.values():
        folder.file_count = db.session.scalar(
            db.select(db.func.count(FileAsset.id)).where(FileAsset.folder_id == folder.id)
        )
    return render_template(
        "files/index.html",
        student=student,
        folders=folders,
        category_names=CATEGORY_NAMES,
        active_page="files",
    )


@files_bp.route("/<category>")
@roles_required(User.ROLE_STUDENT)
def folder(category):
    if category not in (FileFolder.CATEGORY_SENSITIVE, FileFolder.CATEGORY_ACADEMIC):
        abort(404)
    student = current_student()
    folders = ensure_student_folders(student)
    db.session.commit()
    folder_record = folders[category]
    files = db.session.execute(
        db.select(FileAsset)
        .where(FileAsset.folder_id == folder_record.id)
        .order_by(FileAsset.uploaded_at.desc(), FileAsset.id.desc())
    ).scalars().all()
    return render_template(
        "files/folder.html",
        student=student,
        folder=folder_record,
        files=files,
        category=category,
        active_page="files",
    )


@files_bp.route("/<category>/upload", methods=["POST"])
@roles_required(User.ROLE_STUDENT)
def upload(category):
    if category not in (FileFolder.CATEGORY_SENSITIVE, FileFolder.CATEGORY_ACADEMIC):
        abort(404)
    student = current_student()
    try:
        original_name = save_uploaded_file(student, category)
    except ValueError as error:
        flash(str(error), "danger")
        return redirect(url_for("files.folder", category=category))
    flash(f"{original_name} uploaded.", "success")
    return redirect(url_for("files.folder", category=category))


@files_bp.route("/admin/<int:student_id>/<category>/upload", methods=["POST"])
@roles_required(User.ROLE_ADMIN)
def admin_upload(student_id, category):
    if category not in (FileFolder.CATEGORY_SENSITIVE, FileFolder.CATEGORY_ACADEMIC):
        abort(404)
    student = db.get_or_404(Student, student_id)
    try:
        original_name = save_uploaded_file(student, category)
    except ValueError as error:
        flash(str(error), "danger")
        return redirect(
            url_for("students.student_files", student_id=student.id, category=category)
        )
    flash(f"{original_name} uploaded.", "success")
    return redirect(url_for("students.student_files", student_id=student.id, category=category))


@files_bp.route("/<file_id>/open")
@roles_required(User.ROLE_STUDENT, User.ROLE_ADMIN)
def open(file_id):
    asset = db.session.get(FileAsset, file_id)
    if asset is None:
        abort(404)
    authorize_asset(asset)
    physical_path = get_asset_path(asset)
    if not physical_path.is_file():
        abort(404)
    previewable = {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/webp",
        "text/plain",
        "text/csv",
    }
    if asset.mime_type not in previewable:
        return send_file(physical_path, as_attachment=True, download_name=asset.display_name)
    return send_file(
        physical_path,
        mimetype=asset.mime_type,
        as_attachment=False,
        download_name=asset.display_name,
    )


@files_bp.route("/<file_id>/download")
@roles_required(User.ROLE_STUDENT, User.ROLE_ADMIN)
def download(file_id):
    asset = db.session.get(FileAsset, file_id)
    if asset is None:
        abort(404)
    authorize_asset(asset)
    physical_path = get_asset_path(asset)
    if not physical_path.is_file():
        abort(404)
    return send_file(physical_path, as_attachment=True, download_name=asset.display_name)


@files_bp.route("/<file_id>/rename", methods=["POST"])
@roles_required(User.ROLE_STUDENT, User.ROLE_ADMIN)
def rename(file_id):
    asset = db.session.get(FileAsset, file_id)
    if asset is None:
        abort(404)
    authorize_asset(asset)
    display_name = secure_filename(request.form.get("display_name", "").strip())
    if not display_name:
        flash("Enter a valid file name.", "danger")
        return redirect(url_for("files.folder", category=asset.category))
    asset.display_name = display_name[:255]
    db.session.commit()
    flash("File renamed.", "success")
    if current_user.role == User.ROLE_ADMIN:
        return redirect(url_for("students.student_files", student_id=asset.owner_student_id, category=asset.category))
    return redirect(url_for("files.folder", category=asset.category))


@files_bp.route("/<file_id>/delete", methods=["POST"])
@roles_required(User.ROLE_STUDENT, User.ROLE_ADMIN)
def delete(file_id):
    asset = db.session.get(FileAsset, file_id)
    if asset is None:
        abort(404)
    authorize_asset(asset)
    category = asset.category
    owner_id = asset.owner_student_id
    physical_path = get_asset_path(asset)
    if physical_path.is_file():
        physical_path.unlink()
    db.session.delete(asset)
    db.session.commit()
    flash("File deleted.", "success")
    if current_user.role == User.ROLE_ADMIN:
        return redirect(url_for("students.student_files", student_id=owner_id, category=category))
    return redirect(url_for("files.folder", category=category))


@files_bp.route("/<file_id>/share", methods=["POST"])
@roles_required(User.ROLE_STUDENT, User.ROLE_ADMIN)
def share(file_id):
    asset = db.session.get(FileAsset, file_id)
    if asset is None:
        abort(404)
    authorize_asset(asset)
    return ("Sharing is not implemented in this phase.", 501)
