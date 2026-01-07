from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)
    full_name: str
    profile_picture_url: Optional[str] = None

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    password_hash: str
    
    scans: List["Scan"] = Relationship(back_populates="user", sa_relationship_kwargs={"cascade": "all, delete-orphan"})

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int

class UserUpdate(SQLModel):
    full_name: Optional[str] = None
    email: Optional[str] = None

class ScanBase(SQLModel):
    patient_name: str
    doctor_name: str
    upload_date: datetime = Field(default_factory=datetime.utcnow)
    image_path: str

class Scan(ScanBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    
    user: Optional[User] = Relationship(back_populates="scans")
    analysis_results: List["AnalysisResult"] = Relationship(back_populates="scan", sa_relationship_kwargs={"cascade": "all, delete-orphan"})

class ScanRead(ScanBase):
    id: int
    condition_detected: Optional[str] = None
    confidence_score: Optional[float] = None

class AnalysisResultBase(SQLModel):
    condition_detected: str
    confidence_score: float
    bounding_box_json: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class AnalysisResult(AnalysisResultBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    scan_id: int = Field(foreign_key="scan.id")
    
    scan: Optional[Scan] = Relationship(back_populates="analysis_results")

class AnalysisResultRead(AnalysisResultBase):
    id: int

class PasswordResetToken(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    token: str = Field(unique=True, index=True)
    expires_at: datetime
    created_at: datetime = Field(default_factory=datetime.utcnow)
