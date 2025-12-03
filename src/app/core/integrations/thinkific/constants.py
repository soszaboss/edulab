"""Thinkific API constants"""

THINKIFIC_BASE_URL = "https://api.thinkific.com/api/public/v1"
THINKIFIC_API_VERSION = "v1"

# User roles
USER_ROLES = [
    "student",
    "admin",
    "affiliate",
]

# Product types
PRODUCT_TYPES = [
    "Course",
    "Bundle",
]

# Product statuses
PRODUCT_STATUSES = [
    "published",
    "draft",
]

# Order statuses
ORDER_STATUSES = [
    "complete",
    "pending",
    "refunded",
]

# Webhook event types
WEBHOOK_EVENTS = [
    "user.created",
    "user.updated",
    "user.deleted",
    "user.sign_in",
    "enrollment.created",
    "enrollment.updated",
    "enrollment.deleted",
    "order.created",
    "order.updated",
    "order.refunded",
    "course_completed",
    "course.review.created",
]
