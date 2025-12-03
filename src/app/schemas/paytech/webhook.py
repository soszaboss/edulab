"""PayTech Webhook Schemas - Validation des événements webhook"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


# Schema for reading webhook data
class PaytechWebhookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type_event: str
    payload: str
    api_key_sha256: str
    is_verified: bool
    processed: bool
    processing_error: str | None
    payment_id: int | None
    transfer_id: int | None
    received_at: datetime
    processed_at: datetime | None


# Schema for creating webhook log
class PaytechWebhookCreate(BaseModel):
    type_event: str
    payload: str
    api_key_sha256: str
    api_secret_sha256: str
    is_verified: bool = False


# Schema for updating webhook
class PaytechWebhookUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    processed: bool | None = None
    processing_error: str | None = None
    payment_id: int | None = None
    transfer_id: int | None = None
    processed_at: datetime | None = None


# Internal update schema
class PaytechWebhookUpdateInternal(PaytechWebhookUpdate):
    pass


# Refund webhook notification
class RefundWebhookNotification(BaseModel):
    """Notification de remboursement de PayTech"""

    type_event: str  # "refund_complete"
    custom_field: str | None = None
    ref_command: str
    item_name: str
    item_price: int
    currency: str
    command_name: str
    token: str
    env: str
    payment_method: str
    client_phone: str
    api_key_sha256: str
    api_secret_sha256: str


# SMS schema
class SMSCreate(BaseModel):
    """Créer un envoi de SMS"""

    model_config = ConfigDict(extra="forbid")

    destination_number: str
    sms_content: str


# SMS response
class SMSResponse(BaseModel):
    """Réponse PayTech après envoi SMS"""

    success: bool
    message: str
