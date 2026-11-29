from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    full_name: str
    active_organisation_id: Optional[str] = None

class TokenPayload(BaseModel):
    sub: Optional[str] = None
    email: Optional[str] = None
    org_id: Optional[str] = None

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None
    organisation_name: Optional[str] = "Default Individual Workspace"
    pan: Optional[str] = "ABCDE1234F"
    gstin: Optional[str] = None
    org_type: Optional[str] = "INDIVIDUAL"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class OrganisationDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    pan: str
    gstin: Optional[str] = None
    org_type: str
    created_at: datetime

class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str
    full_name: str
    phone: Optional[str] = None
    organisations: List[OrganisationDTO] = []
