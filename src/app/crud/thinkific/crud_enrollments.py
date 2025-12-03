from fastcrud import FastCRUD

from ...models.thinkific.enrollment import ThinkificEnrollment
from ...schemas.thinkific.enrollment import (
    ThinkificEnrollmentCreateInternal,
    ThinkificEnrollmentDelete,
    ThinkificEnrollmentRead,
    ThinkificEnrollmentUpdate,
    ThinkificEnrollmentUpdateInternal,
)

CRUDThinkificEnrollment = FastCRUD[
    ThinkificEnrollment,
    ThinkificEnrollmentCreateInternal,
    ThinkificEnrollmentUpdate,
    ThinkificEnrollmentUpdateInternal,
    ThinkificEnrollmentDelete,
    ThinkificEnrollmentRead,
]
