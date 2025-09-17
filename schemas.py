from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

class ServiceItem(BaseModel):
    name: str
    price: int

class ProfileBase(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
    telegram: Optional[str] = Field(None, max_length=50)
    age: Optional[int] = Field(None, ge=18)
    height_cm: Optional[int] = Field(None)
    weight_kg: Optional[int] = Field(None)
    bust_size: Optional[str] = Field(None, max_length=10)
    hips_size: Optional[str] = Field(None, max_length=10)
    hair_color: Optional[str] = Field(None)
    price_per_hour: Optional[int] = Field(None)
    services_pricing: Optional[List[ServiceItem]] = Field(None)
    description: Optional[str] = Field(None, max_length=2000)

class ProfileCreate(ProfileBase):
    email: EmailStr
    password: str = Field(..., min_length=6)
    name: str
    city: str
    phone: str

class ProfileUpdate(ProfileBase):
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    is_vip: Optional[bool] = None
    admin_comment: Optional[str] = None
    tags: Optional[str] = None
    
class Profile(ProfileBase):
    id: int
    email: EmailStr
    is_active: bool
    is_verified: bool
    is_vip: bool
    cover_image_path: Optional[str]
    verification_image_path: Optional[str]
    admin_comment: Optional[str]
    tags: Optional[str]
    gallery_images_paths: Optional[List[str]] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None