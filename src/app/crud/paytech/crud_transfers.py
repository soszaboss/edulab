"""CRUD Operations for PayTech Transfers"""

from fastcrud import FastCRUD

from ...models.paytech.transfer import Transfer
from ...schemas.paytech.transfer import (
    TransferCreateInternal,
    TransferDelete,
    TransferRead,
    TransferUpdate,
    TransferUpdateInternal,
)

CRUDTransfer = FastCRUD[Transfer, TransferCreateInternal, TransferUpdate, TransferUpdateInternal, TransferDelete, TransferRead]
crud_transfers = CRUDTransfer(Transfer)
