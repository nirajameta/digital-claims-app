import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import aiofiles
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.db.session import get_db
from app.events import publish_claim_submitted
from app.models.claim import Claim, ClaimDocument, ClaimStatus, ClaimType
from app.schemas.claim import CONFIRMATION_TEMPLATE, ClaimCreate, ClaimResponse
from shared.sanitize import sanitize_text
from shared.security import get_current_user_id

router = APIRouter(prefix="/api/claims", tags=["claims"])
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")
ALLOWED_TYPES = {item.strip() for item in settings.allowed_content_types.split(",") if item.strip()}
ALLOWED_EXT = {".pdf", ".jpg", ".jpeg", ".png"}


def _reference_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"CLM-{stamp}-{uuid.uuid4().hex[:8].upper()}"


async def _save_uploads(claim_id: UUID, files: list[UploadFile]) -> list[ClaimDocument]:
    if len(files) > settings.max_files:
        raise HTTPException(status_code=400, detail=f"Maximum {settings.max_files} documents allowed")
    upload_root = Path(settings.upload_dir) / str(claim_id)
    upload_root.mkdir(parents=True, exist_ok=True)
    stored: list[ClaimDocument] = []
    for upload in files:
        if not upload.filename:
            raise HTTPException(status_code=400, detail="Each file must have a filename")
        content_type = (upload.content_type or "").lower()
        suffix = Path(upload.filename).suffix.lower()
        if content_type not in ALLOWED_TYPES or suffix not in ALLOWED_EXT:
            raise HTTPException(status_code=400, detail="Only PDF, JPG, and PNG files are allowed")
        data = await upload.read()
        if not data:
            raise HTTPException(status_code=400, detail="Empty files are not allowed")
        if len(data) > settings.max_upload_bytes:
            raise HTTPException(status_code=400, detail="Each file must be 5 MB or smaller")
        safe = SAFE_NAME.sub("_", Path(upload.filename).name)[:180]
        stored_name = f"{uuid.uuid4().hex}_{safe}"
        dest = upload_root / stored_name
        async with aiofiles.open(dest, "wb") as handle:
            await handle.write(data)
        stored.append(
            ClaimDocument(
                original_filename=sanitize_text(upload.filename, max_length=255),
                stored_filename=stored_name,
                content_type=content_type,
                size_bytes=len(data),
            )
        )
    return stored


@router.post("", response_model=ClaimResponse, status_code=status.HTTP_201_CREATED)
async def submit_claim(
    policy_number: str = Form(...),
    claim_type: str = Form(...),
    incident_date: str = Form(...),
    description: str = Form(...),
    estimated_amount: str = Form(...),
    files: Annotated[list[UploadFile] | None, File()] = None,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    uploads = [item for item in (files or []) if item.filename]
    try:
        payload = ClaimCreate(
            policy_number=policy_number,
            claim_type=claim_type,
            incident_date=incident_date,
            description=description,
            estimated_amount=estimated_amount,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    reference = _reference_number()
    message = CONFIRMATION_TEMPLATE.format(reference=reference)
    claim = Claim(
        user_id=user_id,
        reference_number=reference,
        policy_number=payload.policy_number,
        claim_type=ClaimType(payload.claim_type),
        incident_date=payload.incident_date,
        description=payload.description,
        estimated_amount=payload.estimated_amount,
        status=ClaimStatus.SUBMITTED,
        confirmation_message=message,
    )
    db.add(claim)
    db.flush()
    claim.documents = await _save_uploads(claim.id, uploads)
    db.commit()
    db.refresh(claim)

    publish_claim_submitted(
        {
            "type": "claim.submitted",
            "user_id": str(user_id),
            "claim_id": str(claim.id),
            "reference_number": reference,
            "title": "Claim submitted",
            "message": message,
        }
    )
    return ClaimResponse.model_validate(claim)


@router.get("", response_model=list[ClaimResponse])
def list_claims(user_id: UUID = Depends(get_current_user_id), db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Claim)
        .options(selectinload(Claim.documents))
        .where(Claim.user_id == user_id)
        .order_by(Claim.created_at.desc())
    ).all()
    return [ClaimResponse.model_validate(row) for row in rows]


@router.get("/{claim_id}", response_model=ClaimResponse)
def get_claim(
    claim_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    claim = db.scalar(
        select(Claim).options(selectinload(Claim.documents)).where(Claim.id == claim_id, Claim.user_id == user_id)
    )
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    return ClaimResponse.model_validate(claim)
