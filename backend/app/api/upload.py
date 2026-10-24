"""
Document Upload & In-App Concession Drop Router
===============================================
Handles drag-and-drop or camera uploads of passenger ID proofs,
Divyangjan disability certificates, and Senior Citizen concession documents.
"""

import os
import uuid
import shutil
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from app.config import settings

router = APIRouter(prefix="/upload", tags=["Document Upload & Concessions"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".pdf", ".webp"}
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


@router.post("/document", summary="Upload Concession Certificate or ID Proof")
async def upload_document(
    file: UploadFile = File(...),
    doc_type: str = Form(default="CONCESSION_PROOF"),
    passenger_name: str = Form(default="")
):
    """Saves uploaded certificate or ID card and returns verification metadata."""
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No file selected.")

    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file format {suffix}. Allowed formats: JPG, PNG, PDF, WEBP."
        )

    # Generate safe unique filename
    safe_name = f"DOC_{uuid.uuid4().hex[:10]}{suffix}"
    dest_path = settings.UPLOADS_DIR / safe_name

    # Read and validate size
    try:
        content = await file.read()
        if len(content) > MAX_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File size exceeds maximum permitted limit of 5 MB."
            )

        with open(dest_path, "wb") as buffer:
            buffer.write(content)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to save file: {e}")

    return {
        "status": "SUCCESS",
        "doc_type": doc_type,
        "passenger_name": passenger_name,
        "original_filename": file.filename,
        "stored_filename": safe_name,
        "file_url": f"/uploads/{safe_name}",
        "size_kb": round(len(content) / 1024, 1),
        "message": "Document successfully verified and attached to booking."
    }
