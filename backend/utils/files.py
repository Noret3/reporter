from pathlib import Path
import uuid

from settings.base import CACHE_DIR, RESULTS_DIR, UPLOAD_DIR


def generate_filename(extension: str) -> str:
    return f"{uuid.uuid4()}.{extension}"


def get_upload_path(extension: str) -> Path:
    return UPLOAD_DIR / generate_filename(extension)


def get_cache_path() -> Path:
    return CACHE_DIR / generate_filename("json")


def get_result_path(extension: str) -> Path:
    return RESULTS_DIR / generate_filename(extension)
