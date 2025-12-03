from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from ....core.db.database import async_get_db
from ....core.integrations.paytech.security import verify_webhook_signature
from ....core.logger import logging
from ....crud.paytech.crud_payments import crud_payments
from ....crud.paytech.crud_webhooks import crud_paytech_webhooks
from ....crud.paytech.crud_transfers import crud_transfers
from ....schemas.paytech.payment import PaymentWebhookNotification
from ....schemas.paytech.transfer import TransferWebhookNotification
from ....schemas.paytech.webhook import PaytechWebhookCreate, RefundWebhookNotification

router = APIRouter(prefix="/webhooks", tags=["PayTech Webhooks"])
logger = logging.getLogger(__name__)


@router.post("/payment-success")
async def handle_payment_success(
    request: Request, notification: PaymentWebhookNotification, db: Annotated[AsyncSession, Depends(async_get_db)]
):
    """
    Recevoir notification de paiement réussi depuis PayTech.

    Cette route est appelée par PayTech lorsqu'un paiement est complété avec succès.

    Parameters
    ----------
    notification : PaymentWebhookNotification
        Données de notification PayTech

    Returns
    -------
    dict
        Statut du traitement
    """
    logger.info(f"Received payment success webhook for ref_command: {notification.ref_command}")

    # 1. Vérifier la signature
    is_valid = verify_webhook_signature(notification.api_key_sha256, notification.api_secret_sha256)

    # 2. Logger le webhook
    webhook_log = PaytechWebhookCreate(
        type_event=notification.type_event,
        payload=notification.model_dump_json(),
        api_key_sha256=notification.api_key_sha256,
        api_secret_sha256=notification.api_secret_sha256,
        is_verified=is_valid,
    )

    webhook = await crud_paytech_webhooks.create(db=db, object=webhook_log)

    if not is_valid:
        logger.warning(f"Invalid webhook signature for payment {notification.ref_command}")
        return {"status": "error", "message": "Invalid signature"}

    # 3. Trouver le paiement
    payment = await crud_payments.get(db=db, ref_command=notification.ref_command, is_deleted=False)

    if not payment:
        logger.error(f"Payment not found: {notification.ref_command}")
        await crud_paytech_webhooks.update(
            db=db, object={"processed": True, "processing_error": "Payment not found"}, id=webhook["id"]
        )
        return {"status": "error", "message": "Payment not found"}

    # 4. Mettre à jour le paiement
    if payment["status"] != "completed":
        await crud_payments.update(
            db=db,
            object={
                "status": "completed",
                "payment_method": notification.payment_method,
                "client_phone": notification.client_phone if notification.client_phone else None,
                "completed_at": datetime.now(UTC),
                "updated_at": datetime.now(UTC),
            },
            id=payment["id"],
        )

        logger.info(f"Payment completed: {notification.ref_command}")

        # 5. TODO: Enqueue background task (notification utilisateur, etc.)
        # await queue.pool.enqueue_job(
        #     "send_payment_confirmation_email",
        #     payment["user_id"],
        #     payment["id"]
        # )

    # 6. Marquer webhook comme traité
    await crud_paytech_webhooks.update(
        db=db, object={"processed": True, "payment_id": payment["id"], "processed_at": datetime.now(UTC)}, id=webhook["id"]
    )

    return {"status": "success"}


@router.post("/transfer-callback")
async def handle_transfer_callback(
    request: Request, notification: TransferWebhookNotification, db: Annotated[AsyncSession, Depends(async_get_db)]
):
    """
    Recevoir notification de transfert (success/failed) depuis PayTech.

    Cette route est appelée par PayTech pour notifier du statut d'un transfert.

    Parameters
    ----------
    notification : TransferWebhookNotification
        Données de notification PayTech

    Returns
    -------
    dict
        Statut du traitement
    """
    logger.info(f"Received transfer callback for id_transfer: {notification.id_transfer}, state: {notification.state}")

    # 1. Vérifier la signature
    is_valid = verify_webhook_signature(notification.api_key_sha256, notification.api_secret_sha256)

    # 2. Logger le webhook
    webhook_log = PaytechWebhookCreate(
        type_event=notification.type_event,
        payload=notification.model_dump_json(),
        api_key_sha256=notification.api_key_sha256,
        api_secret_sha256=notification.api_secret_sha256,
        is_verified=is_valid,
    )

    webhook = await crud_paytech_webhooks.create(db=db, object=webhook_log)

    if not is_valid:
        logger.warning(f"Invalid webhook signature for transfer {notification.id_transfer}")
        return {"status": "error", "message": "Invalid signature"}

    # 3. Trouver le transfert
    transfer = await crud_transfers.get(db=db, id_transfer=notification.id_transfer, is_deleted=False)

    if not transfer:
        # Essayer par external_id
        transfer = await crud_transfers.get(db=db, external_id=notification.external_id, is_deleted=False)

    if not transfer:
        logger.error(f"Transfer not found: {notification.id_transfer}")
        await crud_paytech_webhooks.update(
            db=db, object={"processed": True, "processing_error": "Transfer not found"}, id=webhook["id"]
        )
        return {"status": "error", "message": "Transfer not found"}

    # 4. Mettre à jour le transfert
    update_data = {"state": notification.state, "updated_at": datetime.now(UTC)}

    if notification.validate_at:
        try:
            update_data["validate_at"] = datetime.fromisoformat(notification.validate_at.replace("Z", "+00:00"))
        except Exception as e:
            logger.warning(f"Failed to parse validate_at: {e}")

    if notification.failed_at:
        try:
            update_data["failed_at"] = datetime.fromisoformat(notification.failed_at.replace("Z", "+00:00"))
        except Exception as e:
            logger.warning(f"Failed to parse failed_at: {e}")

    if notification.rejected_at:
        try:
            update_data["rejected_at"] = datetime.fromisoformat(notification.rejected_at.replace("Z", "+00:00"))
        except Exception as e:
            logger.warning(f"Failed to parse rejected_at: {e}")

    if notification.service_name:
        update_data["service_name"] = notification.service_name

    await crud_transfers.update(db=db, object=update_data, id=transfer["id"])

    logger.info(f"Transfer updated: {notification.id_transfer} -> {notification.state}")

    # 5. TODO: Notification utilisateur si échec
    # if notification.type_event == "transfer_failed":
    #     await queue.pool.enqueue_job(
    #         "send_transfer_failed_notification",
    #         transfer["user_id"],
    #         transfer["id"]
    #     )

    # 6. Marquer webhook comme traité
    await crud_paytech_webhooks.update(
        db=db, object={"processed": True, "transfer_id": transfer["id"], "processed_at": datetime.now(UTC)}, id=webhook["id"]
    )

    return {"status": "success"}


@router.post("/refund-callback")
async def handle_refund_callback(
    request: Request, notification: RefundWebhookNotification, db: Annotated[AsyncSession, Depends(async_get_db)]
):
    """
    Recevoir notification de remboursement depuis PayTech.

    Cette route est appelée par PayTech lorsqu'un remboursement est complété.

    Parameters
    ----------
    notification : RefundWebhookNotification
        Données de notification PayTech

    Returns
    -------
    dict
        Statut du traitement
    """
    logger.info(f"Received refund callback for ref_command: {notification.ref_command}")

    # 1. Vérifier la signature
    is_valid = verify_webhook_signature(notification.api_key_sha256, notification.api_secret_sha256)

    # 2. Logger le webhook
    webhook_log = PaytechWebhookCreate(
        type_event=notification.type_event,
        payload=notification.model_dump_json(),
        api_key_sha256=notification.api_key_sha256,
        api_secret_sha256=notification.api_secret_sha256,
        is_verified=is_valid,
    )

    webhook = await crud_paytech_webhooks.create(db=db, object=webhook_log)

    if not is_valid:
        logger.warning(f"Invalid webhook signature for refund {notification.ref_command}")
        return {"status": "error", "message": "Invalid signature"}

    # 3. Trouver le paiement
    payment = await crud_payments.get(db=db, ref_command=notification.ref_command, is_deleted=False)

    if not payment:
        logger.error(f"Payment not found for refund: {notification.ref_command}")
        await crud_paytech_webhooks.update(
            db=db, object={"processed": True, "processing_error": "Payment not found"}, id=webhook["id"]
        )
        return {"status": "error", "message": "Payment not found"}

    # 4. Mettre à jour le paiement
    await crud_payments.update(
        db=db, object={"status": "refunded", "updated_at": datetime.now(UTC)}, id=payment["id"]
    )

    logger.info(f"Payment refunded: {notification.ref_command}")

    # 5. TODO: Notification utilisateur
    # await queue.pool.enqueue_job(
    #     "send_refund_notification",
    #     payment["user_id"],
    #     payment["id"]
    # )

    # 6. Marquer webhook comme traité
    await crud_paytech_webhooks.update(
        db=db, object={"processed": True, "payment_id": payment["id"], "processed_at": datetime.now(UTC)}, id=webhook["id"]
    )

    return {"status": "success"}
