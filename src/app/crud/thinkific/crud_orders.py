from fastcrud import FastCRUD

from ...models.thinkific.order import ThinkificOrder
from ...schemas.thinkific.order import (
    ThinkificOrderCreateInternal,
    ThinkificOrderDelete,
    ThinkificOrderRead,
    ThinkificOrderUpdate,
    ThinkificOrderUpdateInternal,
)

CRUDThinkificOrder = FastCRUD[
    ThinkificOrder,
    ThinkificOrderCreateInternal,
    ThinkificOrderUpdate,
    ThinkificOrderUpdateInternal,
    ThinkificOrderDelete,
    ThinkificOrderRead,
]
