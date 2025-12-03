"""CRUD Operations for PayTech Webhooks"""

from fastcrud import FastCRUD

from ...models.paytech.webhook import PaytechWebhook
from ...schemas.paytech.webhook import PaytechWebhookUpdate, PaytechWebhookUpdateInternal

CRUDPaytechWebhook = FastCRUD[
    PaytechWebhook, dict, PaytechWebhookUpdate, PaytechWebhookUpdateInternal, dict, dict
]
crud_paytech_webhooks = CRUDPaytechWebhook(PaytechWebhook)
