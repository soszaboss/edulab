from fastapi import APIRouter

from .health import router as health_router
from .login import router as login_router
from .logout import router as logout_router
from .paytech import (
    payments_router,
    sms_router as paytech_sms_router,
    transfers_router,
    webhooks_router as paytech_webhooks_router,
)
from .posts import router as posts_router
from .rate_limits import router as rate_limits_router
from .tasks import router as tasks_router
from .tiers import router as tiers_router
from .thinkific import (
    courses_router,
    enrollments_router,
    sync_router,
    users_router as thinkific_users_router,
    webhooks_router as thinkific_webhooks_router,
)
from .users import router as users_router

router = APIRouter(prefix="/v1")
router.include_router(health_router)
router.include_router(login_router)
router.include_router(logout_router)
router.include_router(users_router)
router.include_router(posts_router)
router.include_router(tasks_router)
router.include_router(tiers_router)
router.include_router(rate_limits_router)

# PayTech Payment Gateway Integration
paytech_router = APIRouter(prefix="/paytech", tags=["PayTech"])
paytech_router.include_router(payments_router)
paytech_router.include_router(transfers_router)
paytech_router.include_router(paytech_webhooks_router)
paytech_router.include_router(paytech_sms_router)
router.include_router(paytech_router)

# Thinkific LMS Integration
thinkific_router = APIRouter(prefix="/thinkific", tags=["Thinkific"])
thinkific_router.include_router(thinkific_users_router)
thinkific_router.include_router(courses_router)
thinkific_router.include_router(enrollments_router)
thinkific_router.include_router(sync_router)
thinkific_router.include_router(thinkific_webhooks_router)
router.include_router(thinkific_router)
