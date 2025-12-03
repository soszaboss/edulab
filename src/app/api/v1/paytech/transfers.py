from datetime import UTC, datetime
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastcrud import PaginatedListResponse, compute_offset
from sqlalchemy.ext.asyncio import AsyncSession

from ....api.dependencies import get_current_user
from ....core.config import settings
from ....core.db.database import async_get_db
from ....core.exceptions.http_exceptions import ForbiddenException, NotFoundException
from ....core.integrations.paytech import paytech_client
from ....core.logger import logging
from ....crud.paytech.crud_transfers import crud_transfers
from ....schemas.paytech.transfer import PayTechTransferResponse, TransferCreate, TransferCreateInternal, TransferRead

router = APIRouter(prefix="/transfers", tags=["PayTech Transfers"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=PayTechTransferResponse, status_code=201)
async def create_transfer(
    transfer_data: TransferCreate,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Créer un transfert d'argent via PayTech.

    Permet d'envoyer de l'argent vers un numéro de mobile money.

    Parameters
    ----------
    transfer_data : TransferCreate
        Données du transfert

    Returns
    -------
    PayTechTransferResponse
        Résultat du transfert
    """
    # URL de callback
    callback_url = f"{settings.APP_BASE_URL}/api/v1/webhooks/paytech/transfer-callback"

    # Vérifier que l'external_id est unique
    existing = await crud_transfers.exists(db=db, external_id=transfer_data.external_id)
    if existing:
        raise HTTPException(status_code=400, detail="External ID already exists. Use a unique ID for each transfer.")

    try:
        response = await paytech_client.send_money(
            amount=transfer_data.amount,
            destination_number=transfer_data.destination_number,
            service=transfer_data.service,
            callback_url=callback_url,
            external_id=transfer_data.external_id,
        )
    except httpx.HTTPError as e:
        logger.error(f"PayTech API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")

    # Vérifier le succès
    if response.get("success") == 1 or response.get("success") is True:
        transfer_info = response.get("transfer", {})

        # Sauvegarder en DB
        transfer_create = TransferCreateInternal(
            id_transfer=transfer_info.get("id_transfer", ""),
            token_transfer=transfer_info.get("token_transfer"),
            external_id=transfer_data.external_id,
            amount=transfer_info.get("amount", transfer_data.amount),
            amount_xof=transfer_info.get("amount_xof", transfer_data.amount),
            destination_number=transfer_info.get("destination_number", transfer_data.destination_number),
            service=transfer_data.service,
            service_name=transfer_info.get("service_name"),
            service_items_id=transfer_info.get("service_items_id"),
            state=transfer_info.get("state", "pending"),
            fee_percent=transfer_info.get("fee_percent"),
            callback_url=callback_url,
            user_id=current_user["id"],
        )

        await crud_transfers.create(db=db, object=transfer_create)

        logger.info(f"Transfer created: {transfer_data.external_id} for user {current_user['id']}")

    return PayTechTransferResponse(success=response.get("success"), message=response.get("message", ""), transfer=response.get("transfer", {}))


@router.get("/", response_model=PaginatedListResponse[TransferRead])
async def get_user_transfers(
    page: int = 1,
    items_per_page: int = 10,
    state: str | None = None,
    current_user: Annotated[dict, Depends(get_current_user)] = None,
    db: Annotated[AsyncSession, Depends(async_get_db)] = None,
):
    """
    Obtenir la liste des transferts de l'utilisateur connecté.

    Parameters
    ----------
    page : int
        Numéro de page (défaut: 1)
    items_per_page : int
        Nombre d'items par page (défaut: 10)
    state : str, optional
        Filtrer par état (pending, success, failed)

    Returns
    -------
    PaginatedListResponse[TransferRead]
        Liste paginée des transferts
    """
    filters: dict[str, Any] = {"user_id": current_user["id"], "is_deleted": False}

    if state:
        filters["state"] = state

    transfers = await crud_transfers.get_multi(
        db=db, offset=compute_offset(page, items_per_page), limit=items_per_page, schema_to_select=TransferRead, **filters
    )

    return transfers


@router.get("/{transfer_id}", response_model=TransferRead)
async def get_transfer(
    transfer_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Obtenir les détails d'un transfert spécifique.

    Parameters
    ----------
    transfer_id : int
        ID du transfert

    Returns
    -------
    TransferRead
        Détails du transfert
    """
    transfer = await crud_transfers.get(db=db, id=transfer_id, schema_to_select=TransferRead, is_deleted=False)

    if not transfer:
        raise NotFoundException("Transfer not found")

    # Vérifier ownership
    if transfer["user_id"] != current_user["id"] and not current_user["is_superuser"]:
        raise ForbiddenException("Access denied")

    return transfer


@router.get("/{transfer_id}/status")
async def get_transfer_status(
    transfer_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Obtenir le statut d'un transfert depuis PayTech API.

    Cette route interroge directement l'API PayTech pour obtenir le statut
    en temps réel du transfert et met à jour le statut local si nécessaire.

    Parameters
    ----------
    transfer_id : int
        ID du transfert

    Returns
    -------
    dict
        Statut du transfert depuis PayTech
    """
    transfer = await crud_transfers.get(db=db, id=transfer_id, is_deleted=False)

    if not transfer:
        raise NotFoundException("Transfer not found")

    # Vérifier ownership
    if transfer["user_id"] != current_user["id"] and not current_user["is_superuser"]:
        raise ForbiddenException("Access denied")

    try:
        status = await paytech_client.get_transfer_status(transfer["id_transfer"])

        # Mettre à jour le statut local si changé
        if status.get("success") == 1 or status.get("success") is True:
            remote_transfer = status.get("transfer", {})
            remote_state = remote_transfer.get("state")

            if remote_state and remote_state != transfer["state"]:
                update_data = {"state": remote_state, "updated_at": datetime.now(UTC)}

                # Mettre à jour les timestamps
                if remote_transfer.get("validate_at"):
                    update_data["validate_at"] = datetime.fromisoformat(remote_transfer["validate_at"].replace("Z", "+00:00"))
                if remote_transfer.get("failed_at"):
                    update_data["failed_at"] = datetime.fromisoformat(remote_transfer["failed_at"].replace("Z", "+00:00"))
                if remote_transfer.get("rejected_at"):
                    update_data["rejected_at"] = datetime.fromisoformat(remote_transfer["rejected_at"].replace("Z", "+00:00"))

                await crud_transfers.update(db=db, object=update_data, id=transfer_id)

                logger.info(f"Transfer status updated: {transfer['id_transfer']} -> {remote_state}")

        return status

    except httpx.HTTPError as e:
        logger.error(f"PayTech API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")
