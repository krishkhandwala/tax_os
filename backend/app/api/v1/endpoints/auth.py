from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User, Organisation, OrganisationMember, OrgType, MemberRole
from app.schemas.auth import Token, UserRegister, UserLogin, UserProfileResponse, OrganisationDTO
from app.core.security import verify_password, get_password_hash, create_access_token, decode_access_token, oauth2_scheme

router = APIRouter()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user

@router.post("/register", response_model=Token)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User with this email already exists.")
        
    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        phone=user_in.phone
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    org_type_enum = OrgType[user_in.org_type] if user_in.org_type in OrgType.__members__ else OrgType.INDIVIDUAL
    org = Organisation(
        name=user_in.organisation_name or f"{user_in.full_name}'s Workspace",
        pan=user_in.pan or "ABCDE1234F",
        gstin=user_in.gstin,
        org_type=org_type_enum
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    membership = OrganisationMember(
        organisation_id=org.id,
        user_id=user.id,
        role=MemberRole.ADMIN
    )
    db.add(membership)
    db.commit()
    
    access_token = create_access_token(data={"sub": user.id, "email": user.email, "org_id": org.id})
    return Token(
        access_token=access_token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        active_organisation_id=org.id
    )

@router.post("/login", response_model=Token)
def login(login_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == login_in.email).first()
    if not user or not verify_password(login_in.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
        
    membership = db.query(OrganisationMember).filter(OrganisationMember.user_id == user.id).first()
    org_id = membership.organisation_id if membership else None
    
    access_token = create_access_token(data={"sub": user.id, "email": user.email, "org_id": org_id})
    return Token(
        access_token=access_token,
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        active_organisation_id=org_id
    )

@router.get("/me", response_model=UserProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    orgs = []
    for m in current_user.memberships:
        org = m.organisation
        orgs.append(OrganisationDTO(
            id=org.id,
            name=org.name,
            pan=org.pan,
            gstin=org.gstin,
            org_type=org.org_type.value,
            created_at=org.created_at
        ))
        
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        organisations=orgs
    )
