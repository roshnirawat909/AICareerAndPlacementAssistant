from pathlib import Path

from PIL import Image

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def ensure_profile_storage():
    target_dir = Path(__file__).resolve().parent.parent / "assets" / "profile_images"
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir


def validate_image_upload(uploaded_file) -> bool:
    if uploaded_file is None:
        return False

    if not uploaded_file.name:
        return False

    suffix = Path(uploaded_file.name).suffix.lower()
    return suffix in ALLOWED_IMAGE_EXTENSIONS


def save_profile_image(uploaded_file, user_id: int):
    if uploaded_file is None:
        return None

    if not validate_image_upload(uploaded_file):
        raise ValueError("Only JPG, JPEG, and PNG image files are allowed.")

    target_dir = ensure_profile_storage()
    file_extension = Path(uploaded_file.name).suffix.lower()
    file_name = f"profile_{user_id}{file_extension}"
    target_path = target_dir / file_name

    try:
        with Image.open(uploaded_file) as img:
            img = img.convert("RGB")
            img.save(target_path, format="JPEG" if file_extension.lower() in {".jpg", ".jpeg"} else "PNG")
    except Exception as exc:
        raise ValueError(f"Unable to process image: {str(exc)}") from exc

    return str(target_path)


def delete_profile_image(file_path: str):
    if not file_path:
        return

    path = Path(file_path)
    if path.exists():
        path.unlink()
