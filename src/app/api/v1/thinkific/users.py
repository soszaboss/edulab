"""Thinkific Users API endpoints"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastcrud.paginated import PaginatedListResponse, compute_offset, paginated_response
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.db.database import async_get_db
from ....core.integrations.thinkific.client import thinkific_client
from ....crud.thinkific.crud_users import CRUDThinkificUser
from ....models.thinkific.user import ThinkificUser
from ....schemas.thinkific.user import ThinkificUserRead

router = APIRouter(prefix="/users", tags=["Thinkific Users"])

crud_thinkific_users = CRUDThinkificUser(ThinkificUser)


@router.get("", response_model=PaginatedListResponse[ThinkificUserRead])
async def get_thinkific_users(
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    items_per_page: Annotated[int, Query(ge=1, le=100)] = 10,
) -> dict:
    """
    Retrieve paginated list of Thinkific users from local database
    
    This endpoint returns users that have been synced from Thinkific.
    Use the sync endpoint to update the local database with latest data.
    """
    
    users_data = await crud_thinkific_users.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=ThinkificUserRead,
        is_deleted=False,
    )

    return paginated_response(crud_data=users_data, page=page, items_per_page=items_per_page)


@router.get("/{user_id}", response_model=ThinkificUserRead)
async def get_thinkific_user(
    user_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificUserRead:
    """
    Get a specific Thinkific user by ID
    
    Returns the user from local database if it exists.
    """
    
    user = await crud_thinkific_users.get(db=db, schema_to_select=ThinkificUserRead, id=user_id, is_deleted=False)

    if not user:
        raise HTTPException(status_code=404, detail="Thinkific user not found")

    return user


@router.get("/thinkific/{thinkific_id}", response_model=ThinkificUserRead)
async def get_user_by_thinkific_id(
    thinkific_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificUserRead:
    """
    Get a Thinkific user by their Thinkific ID
    
    This is useful for looking up users by their original Thinkific ID.
    """
    
    user = await crud_thinkific_users.get(
        db=db, schema_to_select=ThinkificUserRead, thinkific_id=thinkific_id, is_deleted=False
    )

    if not user:
        raise HTTPException(status_code=404, detail=f"User with Thinkific ID {thinkific_id} not found")

    return user


@router.get("/email/{email}", response_model=ThinkificUserRead)
async def get_user_by_email(
    email: str,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificUserRead:
    """
    Get a Thinkific user by email address
    """
    
    user = await crud_thinkific_users.get(db=db, schema_to_select=ThinkificUserRead, email=email, is_deleted=False)

    if not user:
        raise HTTPException(status_code=404, detail=f"User with email {email} not found")

    return user


@router.post("/sync/{thinkific_id}", response_model=ThinkificUserRead)
async def sync_user_from_thinkific(
    thinkific_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificUserRead:
    """
    Sync a specific user from Thinkific API to local database
    
    This fetches the latest user data from Thinkific and updates or creates
    the user record in the local database.
    """
    
    try:
        # Fetch user from Thinkific API
        thinkific_user_data = await thinkific_client.get_user(thinkific_id)
        
        # Check if user exists locally
        existing_user = await crud_thinkific_users.get(db=db, thinkific_id=thinkific_id)
        
        # Prepare user data
        user_data = {
            "thinkific_id": thinkific_user_data["id"],
            "email": thinkific_user_data["email"],
            "first_name": thinkific_user_data["first_name"],
            "last_name": thinkific_user_data["last_name"],
            "full_name": thinkific_user_data.get("full_name"),
            "company": thinkific_user_data.get("company"),
            "bio": thinkific_user_data.get("bio"),
            "headline": thinkific_user_data.get("headline"),
            "avatar_url": thinkific_user_data.get("avatar_url"),
            "roles": str(thinkific_user_data.get("roles", [])) if thinkific_user_data.get("roles") else None,
            "affiliate_code": thinkific_user_data.get("affiliate_code"),
            "affiliate_commission": thinkific_user_data.get("affiliate_commission"),
            "affiliate_commission_type": thinkific_user_data.get("affiliate_commission_type"),
            "affiliate_payout_email": thinkific_user_data.get("affiliate_payout_email"),
            "external_source": thinkific_user_data.get("external_source"),
            "external_id": thinkific_user_data.get("external_id"),
            "custom_profile_fields": (
                str(thinkific_user_data.get("custom_profile_fields"))
                if thinkific_user_data.get("custom_profile_fields")
                else None
            ),
            "thinkific_created_at": thinkific_user_data.get("created_at"),
            "thinkific_updated_at": thinkific_user_data.get("updated_at"),
            "last_synced_at": datetime.now(UTC),
            "sync_status": "synced",
        }
        
        if existing_user:
            # Update existing user
            user_data["updated_at"] = datetime.now(UTC)
            updated_user = await crud_thinkific_users.update(
                db=db, object=existing_user, object_data=user_data, schema_to_select=ThinkificUserRead
            )
            return updated_user
        else:
            # Create new user
            created_user = await crud_thinkific_users.create(
                db=db, object=user_data, schema_to_select=ThinkificUserRead
            )
            return created_user
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync user from Thinkific: {str(e)}")
