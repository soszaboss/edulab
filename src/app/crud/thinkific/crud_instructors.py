from fastcrud import FastCRUD

from ...models.thinkific.instructor import ThinkificInstructor
from ...schemas.thinkific.instructor import (
    ThinkificInstructorCreateInternal,
    ThinkificInstructorDelete,
    ThinkificInstructorRead,
    ThinkificInstructorUpdate,
    ThinkificInstructorUpdateInternal,
)

CRUDThinkificInstructor = FastCRUD[
    ThinkificInstructor,
    ThinkificInstructorCreateInternal,
    ThinkificInstructorUpdate,
    ThinkificInstructorUpdateInternal,
    ThinkificInstructorDelete,
    ThinkificInstructorRead,
]
