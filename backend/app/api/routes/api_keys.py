from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User
from app.dependencies.auth import get_current_user
from app.schemas.api_key import (
    APIKeyCreate,
    APIKeyResponse,
    ProviderName,
)
from app.services.api_key_services import (
    save_api_key,
    list_user_api_keys,
    delete_api_key,
)

router = APIRouter()

@router.post(
    "/",
    response_model=APIKeyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_or_update_api_key(
    key_data: APIKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return save_api_key(
        db=db,
        user_id=current_user.id,
        provider=key_data.provider,
        api_key=key_data.api_key,
    )

@router.get(
    "/",
    response_model=list[APIKeyResponse],
)
def get_my_api_keys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_user_api_keys(
        db=db,
        user_id=current_user.id,
    )

@router.get(
    "/{provider}",
    response_model=APIKeyResponse,
)
def get_my_provider_key(
    provider: ProviderName,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from sqlalchemy import select
    from app.db.models import APIKey

    stored_key = db.scalar(
        select(APIKey).where(
            APIKey.user_id == current_user.id,
            APIKey.provider == provider,
        )
    )

    if stored_key is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found.",
        )

    return stored_key

@router.delete("/{provider}")
def remove_my_provider_key(
    provider: ProviderName,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_api_key(
        db=db,
        user_id=current_user.id,
        provider=provider,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found.",
        )

    return {"message": "API key deleted successfully."}