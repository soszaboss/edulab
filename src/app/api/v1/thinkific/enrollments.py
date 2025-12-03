"""Thinkific Enrollments API endpoints"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastcrud.paginated import PaginatedListResponse, compute_offset, paginated_response
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.db.database import async_get_db
from ....crud.thinkific.crud_enrollments import CRUDThinkificEnrollment
from ....models.thinkific.enrollment import ThinkificEnrollment
from ....schemas.thinkific.enrollment import ThinkificEnrollmentRead

router = APIRouter(prefix="/enrollments", tags=["Thinkific Enrollments"])

crud_thinkific_enrollments = CRUDThinkificEnrollment(ThinkificEnrollment)


@router.get("", response_model=PaginatedListResponse[ThinkificEnrollmentRead])
async def get_thinkific_enrollments(
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    items_per_page: Annotated[int, Query(ge=1, le=100)] = 10,
    completed: Annotated[bool | None, Query()] = None,
    expired: Annotated[bool | None, Query()] = None,
) -> dict:
    """
    Retrieve paginated list of Thinkific enrollments from local database
    
    Enrollments represent student registrations in courses.
    
    Query params:
    - completed: Filter by completion status
    - expired: Filter by expiry status
    """
    
    filters = {"is_deleted": False}
    if completed is not None:
        filters["completed"] = completed
    if expired is not None:
        filters["expired"] = expired
    
    enrollments_data = await crud_thinkific_enrollments.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=ThinkificEnrollmentRead,
        **filters,
    )

    return paginated_response(crud_data=enrollments_data, page=page, items_per_page=items_per_page)


@router.get("/{enrollment_id}", response_model=ThinkificEnrollmentRead)
async def get_thinkific_enrollment(
    enrollment_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificEnrollmentRead:
    """
    Get a specific Thinkific enrollment by ID
    """
    
    enrollment = await crud_thinkific_enrollments.get(
        db=db, schema_to_select=ThinkificEnrollmentRead, id=enrollment_id, is_deleted=False
    )

    if not enrollment:
        raise HTTPException(status_code=404, detail="Thinkific enrollment not found")

    return enrollment


@router.get("/user/{thinkific_user_id}", response_model=PaginatedListResponse[ThinkificEnrollmentRead])
async def get_enrollments_by_user(
    thinkific_user_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    items_per_page: Annotated[int, Query(ge=1, le=100)] = 10,
) -> dict:
    """
    Get all enrollments for a specific Thinkific user
    
    This shows all courses a user is enrolled in.
    """
    
    enrollments_data = await crud_thinkific_enrollments.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=ThinkificEnrollmentRead,
        thinkific_user_id=thinkific_user_id,
        is_deleted=False,
    )

    return paginated_response(crud_data=enrollments_data, page=page, items_per_page=items_per_page)


@router.get("/course/{thinkific_course_id}", response_model=PaginatedListResponse[ThinkificEnrollmentRead])
async def get_enrollments_by_course(
    thinkific_course_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    items_per_page: Annotated[int, Query(ge=1, le=100)] = 10,
) -> dict:
    """
    Get all enrollments for a specific course
    
    This shows all students enrolled in a particular course.
    """
    
    enrollments_data = await crud_thinkific_enrollments.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=ThinkificEnrollmentRead,
        thinkific_course_id=thinkific_course_id,
        is_deleted=False,
    )

    return paginated_response(crud_data=enrollments_data, page=page, items_per_page=items_per_page)
