"""CRUD Operations for PayTech Payments"""

from fastcrud import FastCRUD

from ...models.paytech.payment import Payment
from ...schemas.paytech.payment import (
    PaymentCreateInternal,
    PaymentDelete,
    PaymentRead,
    PaymentUpdate,
    PaymentUpdateInternal,
)

CRUDPayment = FastCRUD[Payment, PaymentCreateInternal, PaymentUpdate, PaymentUpdateInternal, PaymentDelete, PaymentRead]
crud_payments = CRUDPayment(Payment)
