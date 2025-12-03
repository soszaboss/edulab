"""Thinkific Sync API endpoints - Manual synchronization triggers"""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.db.database import async_get_db
from ....core.integrations.thinkific.client import thinkific_client
from ....core.schemas import OKResponse
from ....crud.thinkific.crud_courses import CRUDThinkificCourse
from ....crud.thinkific.crud_enrollments import CRUDThinkificEnrollment
from ....crud.thinkific.crud_users import CRUDThinkificUser
from ....models.thinkific.course import ThinkificCourse
from ....models.thinkific.enrollment import ThinkificEnrollment
from ....models.thinkific.user import ThinkificUser

router = APIRouter(prefix="/sync", tags=["Thinkific Sync"])

crud_users = CRUDThinkificUser(ThinkificUser)
crud_courses = CRUDThinkificCourse(ThinkificCourse)
crud_enrollments = CRUDThinkificEnrollment(ThinkificEnrollment)


async def _sync_users(db: AsyncSession, page: int = 1, limit: int = 50) -> dict:
    """Internal function to sync users from Thinkific"""
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        # Fetch users from Thinkific API
        users_response = await thinkific_client.get_users(page=page, limit=limit)
        users_data = users_response.get("items", [])
        
        for user_data in users_data:
            try:
                thinkific_id = user_data["id"]
                
                # Check if user exists
                existing_user = await crud_users.get(db=db, thinkific_id=thinkific_id)
                
                # Prepare user data
                user_obj = {
                    "thinkific_id": thinkific_id,
                    "email": user_data["email"],
                    "first_name": user_data["first_name"],
                    "last_name": user_data["last_name"],
                    "full_name": user_data.get("full_name"),
                    "company": user_data.get("company"),
                    "bio": user_data.get("bio"),
                    "headline": user_data.get("headline"),
                    "avatar_url": user_data.get("avatar_url"),
                    "roles": str(user_data.get("roles", [])) if user_data.get("roles") else None,
                    "affiliate_code": user_data.get("affiliate_code"),
                    "affiliate_commission": user_data.get("affiliate_commission"),
                    "affiliate_commission_type": user_data.get("affiliate_commission_type"),
                    "affiliate_payout_email": user_data.get("affiliate_payout_email"),
                    "external_source": user_data.get("external_source"),
                    "external_id": user_data.get("external_id"),
                    "custom_profile_fields": (
                        str(user_data.get("custom_profile_fields"))
                        if user_data.get("custom_profile_fields")
                        else None
                    ),
                    "thinkific_created_at": user_data.get("created_at"),
                    "thinkific_updated_at": user_data.get("updated_at"),
                    "last_synced_at": datetime.now(UTC),
                    "sync_status": "synced",
                }
                
                if existing_user:
                    user_obj["updated_at"] = datetime.now(UTC)
                    await crud_users.update(db=db, object=existing_user, object_data=user_obj)
                    updated_count += 1
                else:
                    await crud_users.create(db=db, object=user_obj)
                    created_count += 1
                    
                synced_count += 1
                
            except Exception as e:
                failed_count += 1
                continue
        
        return {
            "synced": synced_count,
            "created": created_count,
            "updated": updated_count,
            "failed": failed_count,
            "total_available": users_response.get("total", synced_count),
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync users: {str(e)}")


async def _sync_courses(db: AsyncSession, page: int = 1, limit: int = 50) -> dict:
    """Internal function to sync courses from Thinkific"""
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        # Fetch courses from Thinkific API
        courses_response = await thinkific_client.get_courses(page=page, limit=limit)
        courses_data = courses_response.get("items", [])
        
        for course_data in courses_data:
            try:
                thinkific_id = course_data["id"]
                
                # Check if course exists
                existing_course = await crud_courses.get(db=db, thinkific_id=thinkific_id)
                
                # Prepare course data
                course_obj = {
                    "thinkific_id": thinkific_id,
                    "name": course_data["name"],
                    "slug": course_data["slug"],
                    "description": course_data.get("description"),
                    "instructor_id": course_data.get("instructor_id"),
                    "product_id": course_data.get("product_id"),
                    "banner_image_url": course_data.get("banner_image_url"),
                    "card_image_url": course_data.get("card_image_url"),
                    "reviews_enabled": course_data.get("reviews_enabled", False),
                    "keywords": course_data.get("keywords"),
                    "video_ids": str(course_data.get("video_ids", [])) if course_data.get("video_ids") else None,
                    "chapter_ids": str(course_data.get("chapter_ids", [])) if course_data.get("chapter_ids") else None,
                    "thinkific_created_at": course_data.get("created_at"),
                    "thinkific_updated_at": course_data.get("updated_at"),
                    "last_synced_at": datetime.now(UTC),
                    "sync_status": "synced",
                }
                
                if existing_course:
                    course_obj["updated_at"] = datetime.now(UTC)
                    await crud_courses.update(db=db, object=existing_course, object_data=course_obj)
                    updated_count += 1
                else:
                    await crud_courses.create(db=db, object=course_obj)
                    created_count += 1
                    
                synced_count += 1
                
            except Exception as e:
                failed_count += 1
                continue
        
        return {
            "synced": synced_count,
            "created": created_count,
            "updated": updated_count,
            "failed": failed_count,
            "total_available": courses_response.get("total", synced_count),
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync courses: {str(e)}")


async def _sync_enrollments(db: AsyncSession, page: int = 1, limit: int = 50) -> dict:
    """Internal function to sync enrollments from Thinkific"""
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        # Fetch enrollments from Thinkific API
        enrollments_response = await thinkific_client.get_enrollments(page=page, limit=limit)
        enrollments_data = enrollments_response.get("items", [])
        
        for enrollment_data in enrollments_data:
            try:
                thinkific_id = enrollment_data["id"]
                
                # Check if enrollment exists
                existing_enrollment = await crud_enrollments.get(db=db, thinkific_id=thinkific_id)
                
                # Prepare enrollment data
                enrollment_obj = {
                    "thinkific_id": thinkific_id,
                    "thinkific_user_id": enrollment_data["user_id"],
                    "thinkific_course_id": enrollment_data["course_id"],
                    "user_email": enrollment_data.get("user_email"),
                    "course_name": enrollment_data.get("course_name"),
                    "percentage_completed": enrollment_data.get("percentage_completed", 0.0),
                    "completed": enrollment_data.get("completed", False),
                    "completed_at": enrollment_data.get("completed_at"),
                    "expired": enrollment_data.get("expired", False),
                    "expiry_date": enrollment_data.get("expiry_date"),
                    "activated_at": enrollment_data.get("activated_at"),
                    "thinkific_created_at": enrollment_data.get("created_at"),
                    "thinkific_updated_at": enrollment_data.get("updated_at"),
                    "last_synced_at": datetime.now(UTC),
                    "sync_status": "synced",
                }
                
                if existing_enrollment:
                    enrollment_obj["updated_at"] = datetime.now(UTC)
                    await crud_enrollments.update(db=db, object=existing_enrollment, object_data=enrollment_obj)
                    updated_count += 1
                else:
                    await crud_enrollments.create(db=db, object=enrollment_obj)
                    created_count += 1
                    
                synced_count += 1
                
            except Exception as e:
                failed_count += 1
                continue
        
        return {
            "synced": synced_count,
            "created": created_count,
            "updated": updated_count,
            "failed": failed_count,
            "total_available": enrollments_response.get("total", synced_count),
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to sync enrollments: {str(e)}")


@router.post("/users")
async def sync_users(
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=250)] = 50,
    background: Annotated[bool, Query()] = False,
) -> OKResponse:
    """
    Sync users from Thinkific to local database
    
    This fetches users from Thinkific API and creates/updates them locally.
    
    Query params:
    - page: Page number to sync (default: 1)
    - limit: Number of users per page (default: 50, max: 250)
    - background: If true, sync runs in background (default: false)
    """
    
    if background:
        background_tasks.add_task(_sync_users, db, page, limit)
        return OKResponse(message="User sync started in background")
    
    result = await _sync_users(db, page, limit)
    return OKResponse(
        message=f"Synced {result['synced']} users ({result['created']} created, {result['updated']} updated, {result['failed']} failed)"
    )


@router.post("/courses")
async def sync_courses(
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=250)] = 50,
    background: Annotated[bool, Query()] = False,
) -> OKResponse:
    """
    Sync courses from Thinkific to local database
    
    This fetches courses from Thinkific API and creates/updates them locally.
    
    Query params:
    - page: Page number to sync (default: 1)
    - limit: Number of courses per page (default: 50, max: 250)
    - background: If true, sync runs in background (default: false)
    """
    
    if background:
        background_tasks.add_task(_sync_courses, db, page, limit)
        return OKResponse(message="Course sync started in background")
    
    result = await _sync_courses(db, page, limit)
    return OKResponse(
        message=f"Synced {result['synced']} courses ({result['created']} created, {result['updated']} updated, {result['failed']} failed)"
    )


@router.post("/enrollments")
async def sync_enrollments(
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=250)] = 50,
    background: Annotated[bool, Query()] = False,
) -> OKResponse:
    """
    Sync enrollments from Thinkific to local database
    
    This fetches enrollments from Thinkific API and creates/updates them locally.
    
    Query params:
    - page: Page number to sync (default: 1)
    - limit: Number of enrollments per page (default: 50, max: 250)
    - background: If true, sync runs in background (default: false)
    """
    
    if background:
        background_tasks.add_task(_sync_enrollments, db, page, limit)
        return OKResponse(message="Enrollment sync started in background")
    
    result = await _sync_enrollments(db, page, limit)
    return OKResponse(
        message=f"Synced {result['synced']} enrollments ({result['created']} created, {result['updated']} updated, {result['failed']} failed)"
    )


@router.post("/all")
async def sync_all(
    background_tasks: BackgroundTasks,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    background: Annotated[bool, Query()] = True,
) -> OKResponse:
    """
    Sync all data from Thinkific (users, courses, enrollments)
    
    This is a convenience endpoint that triggers sync for all entity types.
    Recommended to run in background due to potentially large data volume.
    
    Query params:
    - background: If true, sync runs in background (default: true)
    """
    
    if background:
        background_tasks.add_task(_sync_users, db, 1, 250)
        background_tasks.add_task(_sync_courses, db, 1, 250)
        background_tasks.add_task(_sync_enrollments, db, 1, 250)
        return OKResponse(message="Full Thinkific sync started in background (users, courses, enrollments)")
    
    # Sync sequentially if not in background
    users_result = await _sync_users(db, 1, 250)
    courses_result = await _sync_courses(db, 1, 250)
    enrollments_result = await _sync_enrollments(db, 1, 250)
    
    return OKResponse(
        message=(
            f"Full sync completed: "
            f"{users_result['synced']} users, "
            f"{courses_result['synced']} courses, "
            f"{enrollments_result['synced']} enrollments"
        )
    )
