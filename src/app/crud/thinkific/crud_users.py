from fastcrud import FastCRUD

from ...models.thinkific.user import ThinkificUser
from ...schemas.thinkific.user import (
    ThinkificUserCreateInternal,
    ThinkificUserDelete,
    ThinkificUserRead,
    ThinkificUserUpdate,
    ThinkificUserUpdateInternal,
)

CRUDThinkificUser = FastCRUD[
    ThinkificUser,
    ThinkificUserCreateInternal,
    ThinkificUserUpdate,
    ThinkificUserUpdateInternal,
    ThinkificUserDelete,
    ThinkificUserRead,
]
