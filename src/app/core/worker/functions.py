import asyncio
import logging
from datetime import UTC, datetime

import uvloop
from arq.worker import Worker

from ...core.config import settings
from ...core.db.database import async_get_db
from ...core.integrations.thinkific.client import thinkific_client
from ...crud.thinkific.crud_courses import CRUDThinkificCourse
from ...crud.thinkific.crud_enrollments import CRUDThinkificEnrollment
from ...crud.thinkific.crud_users import CRUDThinkificUser
from ...models.thinkific.course import ThinkificCourse
from ...models.thinkific.enrollment import ThinkificEnrollment
from ...models.thinkific.user import ThinkificUser

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)


# -------- background tasks --------
async def sample_background_task(ctx: Worker, name: str) -> str:
    await asyncio.sleep(5)
    return f"Task {name} is complete!"


# -------- Thinkific sync tasks --------
async def sync_thinkific_users(ctx: Worker) -> str:
    """
    Background task to sync users from Thinkific to local database
    
    This task is scheduled to run periodically based on THINKIFIC_SYNC_INTERVAL_MINUTES.
    It fetches all users from Thinkific and updates the local database.
    """
    if not settings.THINKIFIC_SYNC_ENABLED:
        return "Thinkific sync is disabled"
    
    logger.info("Starting Thinkific users sync...")
    
    crud_users = CRUDThinkificUser(ThinkificUser)
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        async for db in async_get_db():
            page = 1
            has_more = True
            
            while has_more:
                try:
                    users_response = await thinkific_client.get_users(page=page, limit=100)
                    users_data = users_response.get("items", [])
                    
                    if not users_data:
                        has_more = False
                        break
                    
                    for user_data in users_data:
                        try:
                            thinkific_id = user_data["id"]
                            existing_user = await crud_users.get(db=db, thinkific_id=thinkific_id)
                            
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
                            logger.error(f"Failed to sync user {user_data.get('id')}: {str(e)}")
                            failed_count += 1
                            continue
                    
                    page += 1
                    
                    # Check if there are more pages
                    if len(users_data) < 100:
                        has_more = False
                        
                except Exception as e:
                    logger.error(f"Error fetching users page {page}: {str(e)}")
                    has_more = False
            
            break
        
        result = f"Thinkific users sync completed: {synced_count} synced ({created_count} created, {updated_count} updated, {failed_count} failed)"
        logger.info(result)
        return result
        
    except Exception as e:
        error_msg = f"Thinkific users sync failed: {str(e)}"
        logger.error(error_msg)
        return error_msg


async def sync_thinkific_courses(ctx: Worker) -> str:
    """
    Background task to sync courses from Thinkific to local database
    """
    if not settings.THINKIFIC_SYNC_ENABLED:
        return "Thinkific sync is disabled"
    
    logger.info("Starting Thinkific courses sync...")
    
    crud_courses = CRUDThinkificCourse(ThinkificCourse)
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        async for db in async_get_db():
            page = 1
            has_more = True
            
            while has_more:
                try:
                    courses_response = await thinkific_client.get_courses(page=page, limit=100)
                    courses_data = courses_response.get("items", [])
                    
                    if not courses_data:
                        has_more = False
                        break
                    
                    for course_data in courses_data:
                        try:
                            thinkific_id = course_data["id"]
                            existing_course = await crud_courses.get(db=db, thinkific_id=thinkific_id)
                            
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
                                "chapter_ids": (
                                    str(course_data.get("chapter_ids", [])) if course_data.get("chapter_ids") else None
                                ),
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
                            logger.error(f"Failed to sync course {course_data.get('id')}: {str(e)}")
                            failed_count += 1
                            continue
                    
                    page += 1
                    
                    if len(courses_data) < 100:
                        has_more = False
                        
                except Exception as e:
                    logger.error(f"Error fetching courses page {page}: {str(e)}")
                    has_more = False
            
            break
        
        result = f"Thinkific courses sync completed: {synced_count} synced ({created_count} created, {updated_count} updated, {failed_count} failed)"
        logger.info(result)
        return result
        
    except Exception as e:
        error_msg = f"Thinkific courses sync failed: {str(e)}"
        logger.error(error_msg)
        return error_msg


async def sync_thinkific_enrollments(ctx: Worker) -> str:
    """
    Background task to sync enrollments from Thinkific to local database
    """
    if not settings.THINKIFIC_SYNC_ENABLED:
        return "Thinkific sync is disabled"
    
    logger.info("Starting Thinkific enrollments sync...")
    
    crud_enrollments = CRUDThinkificEnrollment(ThinkificEnrollment)
    synced_count = 0
    created_count = 0
    updated_count = 0
    failed_count = 0
    
    try:
        async for db in async_get_db():
            page = 1
            has_more = True
            
            while has_more:
                try:
                    enrollments_response = await thinkific_client.get_enrollments(page=page, limit=100)
                    enrollments_data = enrollments_response.get("items", [])
                    
                    if not enrollments_data:
                        has_more = False
                        break
                    
                    for enrollment_data in enrollments_data:
                        try:
                            thinkific_id = enrollment_data["id"]
                            existing_enrollment = await crud_enrollments.get(db=db, thinkific_id=thinkific_id)
                            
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
                            logger.error(f"Failed to sync enrollment {enrollment_data.get('id')}: {str(e)}")
                            failed_count += 1
                            continue
                    
                    page += 1
                    
                    if len(enrollments_data) < 100:
                        has_more = False
                        
                except Exception as e:
                    logger.error(f"Error fetching enrollments page {page}: {str(e)}")
                    has_more = False
            
            break
        
        result = f"Thinkific enrollments sync completed: {synced_count} synced ({created_count} created, {updated_count} updated, {failed_count} failed)"
        logger.info(result)
        return result
        
    except Exception as e:
        error_msg = f"Thinkific enrollments sync failed: {str(e)}"
        logger.error(error_msg)
        return error_msg


# -------- base functions --------
async def startup(ctx: Worker) -> None:
    logging.info("Worker Started")


async def shutdown(ctx: Worker) -> None:
    logging.info("Worker end")
