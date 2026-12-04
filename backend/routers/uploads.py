from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException, status


router = APIRouter(
    prefix="/uploads",
    tags=["File Uploads"]
)


UPLOAD_DIRECTORY = Path("uploads")
MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt"
}

UPLOAD_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED
)
async def upload_file(
    file: UploadFile = File(...)
):
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No file was selected"
        )

    original_filename = Path(file.filename).name
    file_extension = Path(original_filename).suffix.lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File type not allowed"
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds the 5 MB limit"
        )

    unique_filename = f"{uuid4().hex}{file_extension}"

    file_path = UPLOAD_DIRECTORY / unique_filename

    file_path.write_bytes(contents)

    return {
        "message": "File uploaded successfully",
        "filename": original_filename,
        "stored_filename": unique_filename,
        "content_type": file.content_type,
        "size": len(contents)
    }