"""Safe file upload and export path management."""

from __future__ import annotations

from pathlib import Path
from fastapi import UploadFile


ALLOWED_CSV_EXTENSIONS = {".csv"}


async def save_uploaded_csv(upload_file: UploadFile, destination: Path) -> Path:
    """Persist an uploaded CSV file after filename/extension validation."""
    filename = Path(upload_file.filename or "dataset.csv").name
    if Path(filename).suffix.lower() not in ALLOWED_CSV_EXTENSIONS:
        raise ValueError("Only .csv files are accepted for dataset upload.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    content = await upload_file.read()
    if not content:
        raise ValueError("Uploaded CSV file is empty.")

    destination.write_bytes(content)
    return destination
