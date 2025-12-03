"""Thinkific Webhooks API endpoints - Receive and process Thinkific webhook events"""

import hmac
import json
from datetime import UTC, datetime
from hashlib import sha256
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.config import settings
from ....core.db.database import async_get_db
from ....core.schemas import OKResponse
from ....crud.thinkific.crud_courses import CRUDThinkificCourse
from ....crud.thinkific.crud_enrollments import CRUDThinkificEnrollment
from ....crud.thinkific.crud_orders import CRUDThinkificOrder
from ....crud.thinkific.crud_users import CRUDThinkificUser
from ....crud.thinkific.crud_webhooks import CRUDThinkificWebhook
from ....models.thinkific.course import ThinkificCourse
from ....models.thinkific.enrollment import ThinkificEnrollment
from ....models.thinkific.order import ThinkificOrder
from ....models.thinkific.user import ThinkificUser
from ....models.thinkific.webhook import ThinkificWebhook

router = APIRouter(prefix="/webhooks", tags=["Thinkific Webhooks"])

crud_webhooks = CRUDThinkificWebhook(ThinkificWebhook)
crud_users = CRUDThinkificUser(ThinkificUser)
crud_courses = CRUDThinkificCourse(ThinkificCourse)
crud_enrollments = CRUDThinkificEnrollment(ThinkificEnrollment)
crud_orders = CRUDThinkificOrder(ThinkificOrder)


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """
    Verify Thinkific webhook signature
    
    Thinkific sends a signature in the X-Thinkific-Webhook-Signature header
    computed as HMAC-SHA256 of the payload using the webhook secret.
    """
    if not settings.THINKIFIC_WEBHOOK_SECRET:
        return True  # Skip verification if no secret configured
    
    expected_signature = hmac.new(
        settings.THINKIFIC_WEBHOOK_SECRET.get_secret_value().encode(),
        payload,
        sha256,
    ).hexdigest()
    
    return hmac.compare_digest(signature, expected_signature)


async def process_user_created(db: AsyncSession, payload: dict) -> None:
    """Process user.created webhook event"""
    user_data = payload.get("user", {})
    thinkific_id = user_data.get("id")
    
    if not thinkific_id:
        return
    
    # Check if user exists
    existing_user = await crud_users.get(db=db, thinkific_id=thinkific_id)
    
    user_obj = {
        "thinkific_id": thinkific_id,
        "email": user_data.get("email"),
        "first_name": user_data.get("first_name"),
        "last_name": user_data.get("last_name"),
        "full_name": user_data.get("full_name"),
        "company": user_data.get("company"),
        "bio": user_data.get("bio"),
        "headline": user_data.get("headline"),
        "avatar_url": user_data.get("avatar_url"),
        "roles": str(user_data.get("roles", [])) if user_data.get("roles") else None,
        "thinkific_created_at": user_data.get("created_at"),
        "thinkific_updated_at": user_data.get("updated_at"),
        "last_synced_at": datetime.now(UTC),
        "sync_status": "synced",
    }
    
    if existing_user:
        user_obj["updated_at"] = datetime.now(UTC)
        await crud_users.update(db=db, object=existing_user, object_data=user_obj)
    else:
        await crud_users.create(db=db, object=user_obj)


async def process_user_updated(db: AsyncSession, payload: dict) -> None:
    """Process user.updated webhook event"""
    await process_user_created(db, payload)  # Same logic as create/update


async def process_enrollment_created(db: AsyncSession, payload: dict) -> None:
    """Process enrollment.created webhook event"""
    enrollment_data = payload.get("enrollment", {})
    thinkific_id = enrollment_data.get("id")
    
    if not thinkific_id:
        return
    
    # Check if enrollment exists
    existing_enrollment = await crud_enrollments.get(db=db, thinkific_id=thinkific_id)
    
    enrollment_obj = {
        "thinkific_id": thinkific_id,
        "thinkific_user_id": enrollment_data.get("user_id"),
        "thinkific_course_id": enrollment_data.get("course_id"),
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
    else:
        await crud_enrollments.create(db=db, object=enrollment_obj)


async def process_enrollment_updated(db: AsyncSession, payload: dict) -> None:
    """Process enrollment.updated webhook event"""
    await process_enrollment_created(db, payload)  # Same logic


async def process_course_completed(db: AsyncSession, payload: dict) -> None:
    """Process course.completed webhook event"""
    enrollment_data = payload.get("enrollment", {})
    thinkific_id = enrollment_data.get("id")
    
    if not thinkific_id:
        return
    
    # Update enrollment to mark as completed
    existing_enrollment = await crud_enrollments.get(db=db, thinkific_id=thinkific_id)
    
    if existing_enrollment:
        enrollment_obj = {
            "completed": True,
            "completed_at": datetime.now(UTC),
            "percentage_completed": 100.0,
            "updated_at": datetime.now(UTC),
            "last_synced_at": datetime.now(UTC),
        }
        await crud_enrollments.update(db=db, object=existing_enrollment, object_data=enrollment_obj)


async def process_order_created(db: AsyncSession, payload: dict) -> None:
    """Process order.created webhook event"""
    order_data = payload.get("order", {})
    thinkific_id = order_data.get("id")
    
    if not thinkific_id:
        return
    
    # Check if order exists
    existing_order = await crud_orders.get(db=db, thinkific_id=thinkific_id)
    
    order_obj = {
        "thinkific_id": thinkific_id,
        "thinkific_user_id": order_data.get("user_id"),
        "thinkific_product_id": order_data.get("product_id"),
        "user_email": order_data.get("user_email"),
        "product_name": order_data.get("product_name"),
        "amount_cents": order_data.get("amount_cents", 0),
        "amount_dollars": order_data.get("amount_dollars", 0.0),
        "status": order_data.get("status", "pending"),
        "payment_method": order_data.get("payment_method"),
        "coupon_code": order_data.get("coupon_code"),
        "discount_amount": order_data.get("discount_amount", 0.0),
        "tax_amount": order_data.get("tax_amount", 0.0),
        "total_amount": order_data.get("total_amount", 0.0),
        "currency": order_data.get("currency", "USD"),
        "completed_at": order_data.get("completed_at"),
        "thinkific_created_at": order_data.get("created_at"),
        "thinkific_updated_at": order_data.get("updated_at"),
        "last_synced_at": datetime.now(UTC),
        "sync_status": "synced",
    }
    
    if existing_order:
        order_obj["updated_at"] = datetime.now(UTC)
        await crud_orders.update(db=db, object=existing_order, object_data=order_obj)
    else:
        await crud_orders.create(db=db, object=order_obj)


async def process_order_updated(db: AsyncSession, payload: dict) -> None:
    """Process order.updated webhook event"""
    await process_order_created(db, payload)  # Same logic


# Map event types to handler functions
WEBHOOK_HANDLERS = {
    "user.created": process_user_created,
    "user.updated": process_user_updated,
    "enrollment.created": process_enrollment_created,
    "enrollment.updated": process_enrollment_updated,
    "course.completed": process_course_completed,
    "order.created": process_order_created,
    "order.updated": process_order_updated,
}


@router.post("")
async def receive_webhook(
    request: Request,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    x_thinkific_webhook_signature: Annotated[str | None, Header()] = None,
) -> OKResponse:
    """
    Receive and process Thinkific webhook events
    
    This endpoint receives webhook events from Thinkific and processes them
    to keep the local database synchronized with Thinkific data.
    
    Supported events:
    - user.created
    - user.updated
    - enrollment.created
    - enrollment.updated
    - course.completed
    - order.created
    - order.updated
    """
    
    # Get raw request body for signature verification
    body = await request.body()
    
    # Verify webhook signature
    if x_thinkific_webhook_signature:
        if not verify_webhook_signature(body, x_thinkific_webhook_signature):
            raise HTTPException(status_code=401, detail="Invalid webhook signature")
    
    # Parse payload
    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    
    event_type = payload.get("event")
    
    if not event_type:
        raise HTTPException(status_code=400, detail="Missing event type")
    
    # Log webhook event
    webhook_record = {
        "event_type": event_type,
        "payload": json.dumps(payload),
        "resource_type": payload.get("event", "").split(".")[0] if "." in payload.get("event", "") else None,
        "resource_id": str(payload.get(payload.get("event", "").split(".")[0], {}).get("id"))
        if "." in payload.get("event", "")
        else None,
        "processed": False,
    }
    
    webhook = await crud_webhooks.create(db=db, object=webhook_record)
    
    # Process webhook event
    handler = WEBHOOK_HANDLERS.get(event_type)
    
    if handler:
        try:
            await handler(db, payload)
            
            # Mark webhook as processed
            await crud_webhooks.update(
                db=db,
                object=webhook,
                object_data={"processed": True, "processed_at": datetime.now(UTC)},
            )
            
            return OKResponse(message=f"Webhook {event_type} processed successfully")
            
        except Exception as e:
            # Log error but don't fail the webhook
            await crud_webhooks.update(
                db=db,
                object=webhook,
                object_data={"processing_error": str(e), "processed_at": datetime.now(UTC)},
            )
            raise HTTPException(status_code=500, detail=f"Error processing webhook: {str(e)}")
    
    # Unknown event type - just log it
    return OKResponse(message=f"Webhook {event_type} received (no handler configured)")
