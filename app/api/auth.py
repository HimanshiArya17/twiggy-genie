import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.core.auth_dependency import get_current_user
from app.models.user import User
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    ProfileUpdate
)
from fastapi.security import OAuth2PasswordRequestForm
router = APIRouter(prefix="/auth", tags=["Authentication"])


def user_response(user: User):
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "phone": user.phone,
        "address": user.address,
        "city": user.city,
        "diet_preference": user.diet_preference,
        "allergens": user.allergens or [],
        "budget": user.budget,
        "latitude": user.latitude,
        "longitude": user.longitude
    }


@router.post("/signup")
def signup(
    request: SignupRequest,
    db: Session = Depends(get_db)
):
    email = request.email.lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        id=str(uuid.uuid4()),
        email=email,
        hashed_password=hash_password(request.password),
        full_name=request.full_name,
        phone=request.phone,
        diet_preference="any",
        allergens=[]
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Account created successfully",
        "user": user_response(user)
    }


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == form_data.username.lower()
    ).first()

    if not user or not verify_password(
        form_data.password, user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user_response(user)
    }
@router.get("/me")
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return user_response(current_user)


@router.patch("/profile")
def update_profile(
    request: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updates = request.model_dump(exclude_unset=True)

    if "diet_preference" in updates:
        allowed = ["any", "veg", "jain", "nonveg"]

        if updates["diet_preference"] not in allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Diet preference must be one of {allowed}"
            )

    for field, value in updates.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": user_response(current_user)
    }