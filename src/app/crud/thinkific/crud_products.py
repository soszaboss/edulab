from fastcrud import FastCRUD

from ...models.thinkific.product import ThinkificProduct
from ...schemas.thinkific.product import (
    ThinkificProductCreateInternal,
    ThinkificProductDelete,
    ThinkificProductRead,
    ThinkificProductUpdate,
    ThinkificProductUpdateInternal,
)

CRUDThinkificProduct = FastCRUD[
    ThinkificProduct,
    ThinkificProductCreateInternal,
    ThinkificProductUpdate,
    ThinkificProductUpdateInternal,
    ThinkificProductDelete,
    ThinkificProductRead,
]
