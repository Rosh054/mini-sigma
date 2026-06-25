import os
import shutil
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.config import settings
from app.database import get_db
from app.models.user import User
from app.schemas.dataset import DatasetResponse, DatasetUploadResponse
from app.services.csv_upload_service import delete_dataset, list_datasets, upload_csv_dataset

router = APIRouter(prefix="/api/datasets", tags=["datasets"])


@router.get("", response_model=list[DatasetResponse])
def get_datasets(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list_datasets(db, user)


@router.post("/upload", response_model=DatasetUploadResponse)
async def upload_dataset(
    file: UploadFile = File(...),
    name: str = Form(""),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only CSV files are supported")

    os.makedirs(settings.upload_dir, exist_ok=True)
    temp_path = os.path.join(settings.upload_dir, f"{uuid.uuid4()}.csv")
    try:
        with open(temp_path, "wb") as out:
            shutil.copyfileobj(file.file, out)
        dataset = upload_csv_dataset(db, user, name, temp_path, file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return DatasetUploadResponse(dataset=dataset)


@router.delete("/{dataset_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_dataset(
    dataset_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        delete_dataset(db, user, dataset_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
