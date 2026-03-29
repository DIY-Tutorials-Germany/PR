"""File upload API route."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status

from app.dependencies import get_current_user
from app.models.user import User
from app.services.upload import handle_upload

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile,
    user: User = Depends(get_current_user),
) -> dict:
    """Upload a file for analysis.

    Supports video (MP4, MOV, AVI), audio (MP3, WAV), text (TXT, PDF),
    and image (JPG, PNG) files.
    """
    try:
        file_path, content_type = await handle_upload(file)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return {
        "file_url": file_path,
        "content_type": content_type,
        "original_filename": file.filename,
    }
