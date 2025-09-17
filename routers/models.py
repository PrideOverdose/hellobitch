from fastapi import APIRouter, Depends, HTTPException, UploadFile, File # <-- Added File and UploadFile
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

import models
import schemas
from database import get_db
from auth import get_current_model
from .profiles import save_uploaded_file

router = APIRouter(
    prefix="/api/models",
    tags=["models_dashboard"]
)

@router.get("/me", response_model=schemas.Profile)
async def read_own_profile(current_model: models.Profile = Depends(get_current_model)):
    """
    Get profile data for the currently logged-in model.
    """
    return current_model

@router.put("/me", response_model=schemas.Profile)
async def update_own_profile(
    profile_update: schemas.ProfileUpdate,
    db: Session = Depends(get_db),
    current_model: models.Profile = Depends(get_current_model)
):
    """
    Update profile data for the currently logged-in model.
    """
    update_data = profile_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(current_model, key, value)
    db.add(current_model)
    db.commit()
    db.refresh(current_model)
    return current_model

@router.post("/me/gallery-photo", response_model=schemas.Profile)
async def upload_gallery_photo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_model: models.Profile = Depends(get_current_model)
):
    """
    Upload a new photo to the gallery for the currently logged-in model.
    """
    new_photo_path = save_uploaded_file(file, "gallery", current_model.id)
    
    if current_model.gallery_images_paths is None:
        current_model.gallery_images_paths = []
    
    current_model.gallery_images_paths.append(new_photo_path)
    flag_modified(current_model, "gallery_images_paths")
    
    db.commit()
    db.refresh(current_model)
    return current_model