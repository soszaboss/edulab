"""PayTech Payment Schemas - Validation des paiements entre Thinkific et PayTech"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from ...core.schemas import PersistentDeletion, TimestampSchema, UUIDSchema


# Base schema with common fields
class PaymentBase(BaseModel):
    item_name: Annotated[str, Field(min_length=1, max_length=255)]
    item_price: Annotated[int, Field(gt=0, description="Price in XOF")]
    command_name: Annotated[str, Field(min_length=1, max_length=500)]


# Full Payment data
class Payment(TimestampSchema, PaymentBase, UUIDSchema, PersistentDeletion):
    token: str
    ref_command: str
    currency: str = "XOF"
    target_payment: str | None = None
    payment_method: str | None = None
    redirect_url: str | None = None
    success_url: str | None = None
    cancel_url: str | None = None
    status: str = "pending"
    client_phone: str | None = None
    custom_field: str | None = None
    env: str = "prod"
    thinkific_user_id: int | None = None
    user_id: int | None = None
    completed_at: datetime | None = None


# Schema for reading payment data (API output)
class PaymentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uuid: str
    token: str
    ref_command: str
    item_name: str
    item_price: int
    currency: str
    command_name: str
    target_payment: str | None
    payment_method: str | None
    redirect_url: str | None
    status: str
    client_phone: str | None
    env: str
    thinkific_user_id: int | None
    user_id: int | None
    created_at: datetime
    completed_at: datetime | None


# Schema for creating payment request (API input)
class PaymentRequestCreate(BaseModel):
    """Demande de création d'un lien de paiement pour utilisateur Thinkific"""

    model_config = ConfigDict(extra="forbid")

    item_name: Annotated[str, Field(min_length=1, max_length=255, examples=["Premium Course Access"])]
    item_price: Annotated[int, Field(gt=0, description="Price in XOF", examples=[5000])]
    command_name: Annotated[str, Field(min_length=1, max_length=500, examples=["Python Masterclass Enrollment"])]
    target_payment: Annotated[
        str | None, Field(default=None, examples=["Orange Money, Wave"], description="Comma-separated payment methods")
    ]
    custom_field: Annotated[str | None, Field(default=None, description="JSON string for custom data")]
    thinkific_user_id: Annotated[
        int | None, Field(default=None, description="ID utilisateur Thinkific associé au paiement")
    ]


# Internal schema for creating payment in DB
class PaymentCreateInternal(PaymentBase):
    token: str
    ref_command: str
    currency: str = "XOF"
    redirect_url: str | None = None
    success_url: str | None = None
    cancel_url: str | None = None
    target_payment: str | None = None
    custom_field: str | None = None
    env: str = "prod"
    status: str = "pending"
    thinkific_user_id: int | None = None
    user_id: int | None = None


# Schema for updating payments
class PaymentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Annotated[str | None, Field(default=None)]
    payment_method: Annotated[str | None, Field(default=None)]
    client_phone: Annotated[str | None, Field(default=None)]
    completed_at: Annotated[datetime | None, Field(default=None)]
    thinkific_user_id: Annotated[int | None, Field(default=None)]


# Internal update schema
class PaymentUpdateInternal(PaymentUpdate):
    updated_at: datetime


# Schema for payment deletion (soft delete)
class PaymentDelete(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_deleted: bool
    deleted_at: datetime


# PayTech API response
class PayTechPaymentResponse(BaseModel):
    """Réponse PayTech après création de paiement"""

    success: int | bool
    token: str
    redirect_url: str
    redirectUrl: str | None = None  # PayTech envoie parfois les deux


# Webhook notification schema
class PaymentWebhookNotification(BaseModel):
    """Notification de paiement réussi de PayTech"""

    type_event: str  # "sale_complete"
    custom_field: str | None = None
    ref_command: str
    item_name: str
    item_price: int
    currency: str
    command_name: str
    token: str
    env: str  # "prod" ou "test"
    payment_method: str
    client_phone: str
    api_key_sha256: str
    api_secret_sha256: str
