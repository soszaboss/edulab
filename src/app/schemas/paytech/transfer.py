"""PayTech Transfer Schemas - Validation des transferts vers mobile money"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from ...core.schemas import PersistentDeletion, TimestampSchema, UUIDSchema


# Base schema with common fields
class TransferBase(BaseModel):
    amount: Annotated[int, Field(gt=0, description="Amount in XOF")]
    destination_number: Annotated[str, Field(pattern=r"^\+?[0-9]{8,15}$", examples=["+221771234567"])]
    service: Annotated[str, Field(min_length=1, examples=["Orange Money Senegal", "Wave"])]


# Full Transfer data
class Transfer(TimestampSchema, TransferBase, UUIDSchema, PersistentDeletion):
    id_transfer: str
    token_transfer: str | None = None
    external_id: str
    amount_xof: int
    service_name: str | None = None
    service_items_id: str | None = None
    state: str = "pending"
    fee_percent: float | None = None
    callback_url: str | None = None
    thinkific_user_id: int | None = None
    user_id: int | None = None
    validate_at: datetime | None = None
    failed_at: datetime | None = None
    rejected_at: datetime | None = None


# Schema for reading transfer data (API output)
class TransferRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    uuid: str
    id_transfer: str
    token_transfer: str | None
    external_id: str
    amount: int
    amount_xof: int
    destination_number: str
    service: str
    service_name: str | None
    state: str
    fee_percent: float | None
    thinkific_user_id: int | None
    user_id: int | None
    created_at: datetime
    validate_at: datetime | None
    failed_at: datetime | None
    rejected_at: datetime | None


# Schema for creating transfer (API input)
class TransferCreate(BaseModel):
    """Créer un transfert d'argent vers mobile money pour utilisateur Thinkific"""

    model_config = ConfigDict(extra="forbid")

    amount: Annotated[int, Field(gt=0, description="Amount in XOF", examples=[1000])]
    destination_number: Annotated[
        str, Field(pattern=r"^\+?[0-9]{8,15}$", examples=["+221771234567"], description="Phone number with country code")
    ]
    service: Annotated[
        str,
        Field(
            min_length=1,
            examples=["Orange Money Senegal", "Wave", "Moov Money BJ"],
            description="Mobile money service name",
        ),
    ]
    external_id: Annotated[
        str, Field(min_length=1, max_length=100, examples=["UNIQUE_ID_123"], description="Your unique transaction ID")
    ]
    thinkific_user_id: Annotated[
        int | None, Field(default=None, description="ID utilisateur Thinkific associé au transfert")
    ]


# Internal schema for creating transfer in DB
class TransferCreateInternal(TransferBase):
    id_transfer: str
    token_transfer: str | None = None
    external_id: str
    amount_xof: int
    service_name: str | None = None
    service_items_id: str | None = None
    state: str = "pending"
    fee_percent: float | None = None
    callback_url: str | None = None
    thinkific_user_id: int | None = None
    user_id: int | None = None


# Schema for updating transfers
class TransferUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state: Annotated[str | None, Field(default=None)]
    validate_at: Annotated[datetime | None, Field(default=None)]
    failed_at: Annotated[datetime | None, Field(default=None)]
    rejected_at: Annotated[datetime | None, Field(default=None)]
    service_name: Annotated[str | None, Field(default=None)]
    thinkific_user_id: Annotated[int | None, Field(default=None)]


# Internal update schema
class TransferUpdateInternal(TransferUpdate):
    updated_at: datetime


# Schema for transfer deletion (soft delete)
class TransferDelete(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_deleted: bool
    deleted_at: datetime


# PayTech API response
class PayTechTransferResponse(BaseModel):
    """Réponse PayTech après création de transfert"""

    success: int | bool
    message: str
    transfer: dict


# Webhook notification schema
class TransferWebhookNotification(BaseModel):
    """Notification de transfert (success/failed) de PayTech"""

    type_event: str  # "transfer_success" ou "transfer_failed"
    created_at: str
    external_id: str
    token_transfer: str | None = None
    id_transfer: str
    amount: int
    amount_xof: int
    service_items_id: str
    service_name: str
    state: str  # "pending", "success", "failed"
    destination_number: str
    validate_at: str | None = None
    failed_at: str | None = None
    fee_percent: float | None = None
    rejected_at: str | None = None
    api_key_sha256: str
    api_secret_sha256: str
