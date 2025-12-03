"""Thinkific Courses API endpoints"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastcrud.paginated import PaginatedListResponse, compute_offset, paginated_response
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.db.database import async_get_db
from ....crud.thinkific.crud_courses import CRUDThinkificCourse
from ....models.thinkific.course import ThinkificCourse
from ....schemas.thinkific.course import ThinkificCourseRead

router = APIRouter(prefix="/courses", tags=["Thinkific Courses"])

crud_thinkific_courses = CRUDThinkificCourse(ThinkificCourse)


@router.get("", response_model=PaginatedListResponse[ThinkificCourseRead])
async def get_thinkific_courses(
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: Annotated[int, Query(ge=1)] = 1,
    items_per_page: Annotated[int, Query(ge=1, le=100)] = 10,
) -> dict:
    """
    Retrieve paginated list of Thinkific courses from local database
    
    Returns courses that have been synced from Thinkific.
    These represent the course catalog available on your Thinkific site.
    """
    
    courses_data = await crud_thinkific_courses.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
        schema_to_select=ThinkificCourseRead,
        is_deleted=False,
    )

    return paginated_response(crud_data=courses_data, page=page, items_per_page=items_per_page)


@router.get("/{course_id}", response_model=ThinkificCourseRead)
async def get_thinkific_course(
    course_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificCourseRead:
    """
    Get a specific Thinkific course by ID
    """
    
    course = await crud_thinkific_courses.get(
        db=db, schema_to_select=ThinkificCourseRead, id=course_id, is_deleted=False
    )

    if not course:
        raise HTTPException(status_code=404, detail="Thinkific course not found")

    return course


@router.get("/thinkific/{thinkific_id}", response_model=ThinkificCourseRead)
async def get_course_by_thinkific_id(
    thinkific_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificCourseRead:
    """
    Get a Thinkific course by its Thinkific ID
    """
    
    course = await crud_thinkific_courses.get(
        db=db, schema_to_select=ThinkificCourseRead, thinkific_id=thinkific_id, is_deleted=False
    )

    if not course:
        raise HTTPException(status_code=404, detail=f"Course with Thinkific ID {thinkific_id} not found")

    return course


@router.get("/slug/{slug}", response_model=ThinkificCourseRead)
async def get_course_by_slug(
    slug: str,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> ThinkificCourseRead:
    """
    Get a Thinkific course by slug
    
    The slug is the URL-friendly identifier for the course.
    """
    
    course = await crud_thinkific_courses.get(db=db, schema_to_select=ThinkificCourseRead, slug=slug, is_deleted=False)

    if not course:
        raise HTTPException(status_code=404, detail=f"Course with slug '{slug}' not found")

    return course
