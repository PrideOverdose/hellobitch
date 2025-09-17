from sqlalchemy import Column, Integer, String, Boolean, Text, BigInteger
from sqlalchemy.dialects.postgresql import JSONB
from database import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    city = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=False)
    telegram = Column(String(50), nullable=True)
    age = Column(Integer, nullable=True)
    height_cm = Column(Integer, nullable=True)
    weight_kg = Column(Integer, nullable=True)
    bust_size = Column(String(10), nullable=True)
    hips_size = Column(String(10), nullable=True)
    hair_color = Column(String(50), nullable=True)
    price_per_hour = Column(Integer, nullable=True)
    services_pricing = Column(JSONB, nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    is_vip = Column(Boolean, default=False)
    cover_image_path = Column(String, nullable=True)
    verification_image_path = Column(String, nullable=True)
    gallery_images_paths = Column(JSONB, nullable=True)
    admin_comment = Column(Text, nullable=True)
    tags = Column(String, nullable=True)

    def __str__(self) -> str:
        return self.name

class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(BigInteger, unique=True, index=True)
    username = Column(String, nullable=True)
    messages = Column(JSONB, nullable=True)