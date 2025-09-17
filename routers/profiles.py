from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from typing import List, Optional
import shutil
from sqlalchemy.orm import Session
import uuid
import models
import schemas
from database import get_db
from auth import get_current_admin

router = APIRouter(
    prefix="/api",
    tags=["profiles"]
)

def save_uploaded_file(file: UploadFile, prefix: str, profile_id: int) -> str:
    file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_filename = f"{prefix}_{profile_id}_{uuid.uuid4()}.{file_extension}"
    file_location = f"uploads/{unique_filename}"
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
    return file_location

# --- ПУБЛИЧНЫЕ МАРШРУТЫ ---

@router.get("/profiles/", response_model=List[schemas.Profile])
async def get_public_profiles(
    city: Optional[str] = None, 
    hair_color: Optional[str] = None,
    price_min: Optional[int] = None,
    price_max: Optional[int] = None,
    db: Session = Depends(get_db)
):
    query = db.query(models.Profile).filter(models.Profile.is_active == True)
    if city:
        query = query.filter(models.Profile.city.ilike(f"%{city}%"))
    if hair_color:
        query = query.filter(models.Profile.hair_color == hair_color)
    if price_min is not None:
        query = query.filter(models.Profile.price_per_hour >= price_min)
    if price_max is not None:
        query = query.filter(models.Profile.price_per_hour <= price_max)
    profiles = query.order_by(models.Profile.id.desc()).all()
    return profiles

@router.get("/profiles/{profile_id}", response_model=schemas.Profile)
async def get_profile_details(profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not profile or not profile.is_active:
        raise HTTPException(status_code=404, detail="Анкета не найдена")
    return profile

@router.post("/profiles/{profile_id}/cover-photo/", response_model=schemas.Profile)
async def upload_cover_photo(profile_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    db_profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Анкета не найдена")

    db_profile.cover_image_path = save_uploaded_file(file, "cover", profile_id)
    db.commit()
    db.refresh(db_profile)
    return db_profile

@router.post("/profiles/{profile_id}/verification-photo/", status_code=200)
async def upload_verification_photo(profile_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    db_profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Анкета не найдена")

    db_profile.verification_image_path = save_uploaded_file(file, "verification", profile_id)
    db.commit()
    return {"info": "Верификационное фото загружено."}


# --- АДМИНСКИЕ МАРШРУТЫ ---

@router.get("/admin/profiles/", response_model=List[schemas.Profile])
async def get_all_profiles_for_admin(db: Session = Depends(get_db), user: str = Depends(get_current_admin)):
    profiles = db.query(models.Profile).order_by(models.Profile.id.desc()).all()
    return profiles

@router.patch("/admin/profiles/{profile_id}/approve", response_model=schemas.Profile)
async def approve_profile(profile_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_admin)):
    db_profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Анкета не найдена")
    
    db_profile.is_active = True
    db.commit()
    db.refresh(db_profile)
    return db_profile

@router.put("/admin/profiles/{profile_id}", response_model=schemas.Profile)
async def update_profile_by_admin(profile_id: int, profile_update: schemas.ProfileUpdate, db: Session = Depends(get_db), user: str = Depends(get_current_admin)):
    db_profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Анкета не найдена")
        
    update_data = profile_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_profile, key, value)
        
    db.commit()
    db.refresh(db_profile)
    return db_profile

@router.delete("/admin/profiles/{profile_id}", status_code=204)
async def delete_profile_by_admin(profile_id: int, db: Session = Depends(get_db), user: str = Depends(get_current_admin)):
    db_profile = db.query(models.Profile).filter(models.Profile.id == profile_id).first()
    if not db_profile:
        raise HTTPException(status_code=404, detail="Анкета не найдена")
    
    db.delete(db_profile)
    db.commit()
    return