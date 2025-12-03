from fastcrud import FastCRUD

from ...models.thinkific.course import ThinkificCourse
from ...schemas.thinkific.course import (
    ThinkificCourseCreateInternal,
    ThinkificCourseDelete,
    ThinkificCourseRead,
    ThinkificCourseUpdate,
    ThinkificCourseUpdateInternal,
)

CRUDThinkificCourse = FastCRUD[
    ThinkificCourse,
    ThinkificCourseCreateInternal,
    ThinkificCourseUpdate,
    ThinkificCourseUpdateInternal,
    ThinkificCourseDelete,
    ThinkificCourseRead,
]
