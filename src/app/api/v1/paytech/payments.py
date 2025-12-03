import uuid
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends, HTTPException
from fastcrud import PaginatedListResponse, compute_offset
from sqlalchemy.ext.asyncio import AsyncSession

from ....api.dependencies import get_current_superuser, get_current_user
from ....core.config import settings
from ....core.db.database import async_get_db
from ....core.exceptions.http_exceptions import ForbiddenException, NotFoundException
from ....core.integrations.paytech import paytech_client
from ....core.logger import logging
from ....crud.paytech.crud_payments import crud_payments
from ....schemas.paytech.payment import (
    PaymentCreateInternal,
    PaymentRead,
    PaymentRequestCreate,
    PayTechPaymentResponse,
)

router = APIRouter(prefix="/payments", tags=["PayTech Payments"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=PayTechPaymentResponse, status_code=201)
async def create_payment_request(
    payment_data: PaymentRequestCreate,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Créer une demande de paiement PayTech.

    Cette route génère un lien de paiement PayTech que l'utilisateur peut utiliser
    pour effectuer un paiement via mobile money ou carte bancaire.

    Returns
    -------
    PayTechPaymentResponse
        Token et URL de redirection vers la page de paiement PayTech
    """
    # Générer ref_command unique
    ref_command = f"PAY-{uuid.uuid4().hex[:20].upper()}"

    # URLs de callback (à adapter selon votre domaine)
    base_url = settings.APP_BASE_URL
    ipn_url = f"{base_url}/api/v1/webhooks/paytech/payment-success"
    refund_notif_url = f"{base_url}/api/v1/webhooks/paytech/refund-callback"
    success_url = f"{base_url}/payment/success?ref={ref_command}"
    cancel_url = f"{base_url}/payment/cancel?ref={ref_command}"

    # Appeler PayTech API
    try:
        response = await paytech_client.request_payment(
            item_name=payment_data.item_name,
            item_price=payment_data.item_price,
            ref_command=ref_command,
            command_name=payment_data.command_name,
            ipn_url=ipn_url,
            success_url=success_url,
            cancel_url=cancel_url,
            refund_notif_url=refund_notif_url,
            target_payment=payment_data.target_payment,
            custom_field=payment_data.custom_field,
        )
    except httpx.HTTPError as e:
        logger.error(f"PayTech API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")

    # Vérifier le succès
    if not response.get("success"):
        logger.error(f"PayTech payment creation failed: {response}")
        raise HTTPException(status_code=400, detail="Payment creation failed")

    # Sauvegarder en DB
    payment_create = PaymentCreateInternal(
        token=response["token"],
        ref_command=ref_command,
        item_name=payment_data.item_name,
        item_price=payment_data.item_price,
        command_name=payment_data.command_name,
        redirect_url=response.get("redirect_url") or response.get("redirectUrl"),
        success_url=success_url,
        cancel_url=cancel_url,
        target_payment=payment_data.target_payment,
        custom_field=payment_data.custom_field,
        user_id=current_user["id"],
        status="pending",
        env=settings.PAYTECH_ENV,
    )

    await crud_payments.create(db=db, object=payment_create)

    logger.info(f"Payment created: {ref_command} for user {current_user['id']}")

    return PayTechPaymentResponse(
        success=response["success"],
        token=response["token"],
        redirect_url=response.get("redirect_url") or response.get("redirectUrl"),
        redirectUrl=response.get("redirectUrl"),
    )


@router.get("/", response_model=PaginatedListResponse[PaymentRead])
async def get_user_payments(
    page: int = 1,
    items_per_page: int = 10,
    status: str | None = None,
    current_user: Annotated[dict, Depends(get_current_user)] = None,
    db: Annotated[AsyncSession, Depends(async_get_db)] = None,
):
    """
    Obtenir la liste des paiements de l'utilisateur connecté.

    Parameters
    ----------
    page : int
        Numéro de page (défaut: 1)
    items_per_page : int
        Nombre d'items par page (défaut: 10)
    status : str, optional
        Filtrer par statut (pending, completed, failed, etc.)

    Returns
    -------
    PaginatedListResponse[PaymentRead]
        Liste paginée des paiements
    """
    filters: dict[str, Any] = {"user_id": current_user["id"], "is_deleted": False}

    if status:
        filters["status"] = status

    payments = await crud_payments.get_multi(
        db=db, offset=compute_offset(page, items_per_page), limit=items_per_page, schema_to_select=PaymentRead, **filters
    )

    return payments


@router.get("/{payment_id}", response_model=PaymentRead)
async def get_payment(
    payment_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Obtenir les détails d'un paiement spécifique.

    Parameters
    ----------
    payment_id : int
        ID du paiement

    Returns
    -------
    PaymentRead
        Détails du paiement
    """
    payment = await crud_payments.get(db=db, id=payment_id, schema_to_select=PaymentRead, is_deleted=False)

    if not payment:
        raise NotFoundException("Payment not found")

    # Vérifier ownership
    if payment["user_id"] != current_user["id"] and not current_user["is_superuser"]:
        raise ForbiddenException("Access denied")

    return payment


@router.get("/{payment_id}/status")
async def get_payment_status(
    payment_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Obtenir le statut d'un paiement depuis PayTech API.

    Cette route interroge directement l'API PayTech pour obtenir le statut
    en temps réel du paiement.

    Parameters
    ----------
    payment_id : int
        ID du paiement

    Returns
    -------
    dict
        Statut du paiement depuis PayTech
    """
    payment = await crud_payments.get(db=db, id=payment_id, is_deleted=False)

    if not payment:
        raise NotFoundException("Payment not found")

    # Vérifier ownership
    if payment["user_id"] != current_user["id"] and not current_user["is_superuser"]:
        raise ForbiddenException("Access denied")

    try:
        status = await paytech_client.get_payment_status(payment["token"])
        return status
    except httpx.HTTPError as e:
        logger.error(f"PayTech API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")


@router.post("/{payment_id}/refund")
async def refund_payment(
    payment_id: int,
    current_user: Annotated[dict, Depends(get_current_superuser)],  # Superuser only
    db: Annotated[AsyncSession, Depends(async_get_db)],
):
    """
    Rembourser un paiement (admin uniquement).

    Seuls les superusers peuvent initier un remboursement.

    Parameters
    ----------
    payment_id : int
        ID du paiement à rembourser

    Returns
    -------
    dict
        Résultat du remboursement
    """
    payment = await crud_payments.get(db=db, id=payment_id, is_deleted=False)

    if not payment:
        raise NotFoundException("Payment not found")

    if payment["status"] != "completed":
        raise HTTPException(status_code=400, detail="Can only refund completed payments")

    try:
        result = await paytech_client.refund_payment(payment["ref_command"])

        if result.get("success") == 1 or result.get("success") is True:
            # Mettre à jour le statut
            from datetime import UTC, datetime

            await crud_payments.update(
                db=db,
                object={"status": "refunded", "updated_at": datetime.now(UTC)},
                id=payment_id,
            )

            logger.info(f"Payment refunded: {payment['ref_command']} by admin {current_user['id']}")

            return {"success": True, "message": "Refund initiated", "details": result}
        else:
            raise HTTPException(status_code=400, detail=result.get("message", "Refund failed"))

    except httpx.HTTPError as e:
        logger.error(f"PayTech API error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PayTech API error: {str(e)}")
