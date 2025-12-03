"""PayTech API client."""

from typing import Any

import httpx

from ...config import settings
from .constants import (
    ACCOUNT_INFO_ENDPOINT,
    PAYMENT_REFUND_ENDPOINT,
    PAYMENT_REQUEST_ENDPOINT,
    PAYMENT_STATUS_ENDPOINT,
    PAYTECH_BASE_URL,
    SMS_SEND_ENDPOINT,
    TRANSFER_FUND_ENDPOINT,
    TRANSFER_HISTORY_ENDPOINT,
    TRANSFER_STATUS_ENDPOINT,
)


class PayTechClient:
    """Client for PayTech API."""

    def __init__(self):
        self.base_url = PAYTECH_BASE_URL
        self.api_key = settings.PAYTECH_API_KEY
        self.api_secret = settings.PAYTECH_API_SECRET

    def _get_headers(self) -> dict[str, str]:
        """Get headers for PayTech API requests."""
        return {
            "API_KEY": self.api_key,
            "API_SECRET": self.api_secret,
            "Content-Type": "application/json",
        }

    async def request_payment(
        self,
        item_name: str,
        item_price: int,
        ref_command: str,
        command_name: str,
        ipn_url: str,
        success_url: str,
        cancel_url: str,
        currency: str = "XOF",
        target_payment: str | None = None,
        custom_field: str | None = None,
        refund_notif_url: str | None = None,
    ) -> dict[str, Any]:
        """
        Créer une demande de paiement PayTech.

        Parameters
        ----------
        item_name : str
            Nom de l'article
        item_price : int
            Prix en XOF
        ref_command : str
            Référence unique de la commande
        command_name : str
            Nom de la commande
        ipn_url : str
            URL de callback pour notification de paiement
        success_url : str
            URL de redirection après succès
        cancel_url : str
            URL de redirection après annulation
        currency : str, optional
            Devise (défaut: XOF)
        target_payment : str, optional
            Méthodes de paiement ciblées (ex: "Orange Money, Wave")
        custom_field : str, optional
            Données personnalisées (JSON string)
        refund_notif_url : str, optional
            URL de callback pour notification de remboursement

        Returns
        -------
        dict
            Réponse PayTech avec token et redirect_url
        """
        payload = {
            "item_name": item_name,
            "item_price": item_price,
            "currency": currency,
            "ref_command": ref_command,
            "command_name": command_name,
            "ipn_url": ipn_url,
            "success_url": success_url,
            "cancel_url": cancel_url,
        }

        if target_payment:
            payload["target_payment"] = target_payment
        if custom_field:
            payload["custom_field"] = custom_field
        if refund_notif_url:
            payload["refund_notif_url"] = refund_notif_url

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{PAYMENT_REQUEST_ENDPOINT}",
                headers=self._get_headers(),
                json=payload,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_payment_status(self, token_payment: str) -> dict[str, Any]:
        """
        Obtenir le statut d'un paiement.

        Parameters
        ----------
        token_payment : str
            Token du paiement

        Returns
        -------
        dict
            Statut du paiement
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{PAYMENT_STATUS_ENDPOINT}",
                headers=self._get_headers(),
                params={"token_payment": token_payment},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def refund_payment(self, ref_command: str) -> dict[str, Any]:
        """
        Rembourser un paiement.

        Parameters
        ----------
        ref_command : str
            Référence de la commande à rembourser

        Returns
        -------
        dict
            Résultat du remboursement
        """
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{PAYMENT_REFUND_ENDPOINT}",
                headers=self._get_headers(),
                data={"ref_command": ref_command},  # Form data
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def send_money(
        self, amount: int, destination_number: str, service: str, callback_url: str, external_id: str
    ) -> dict[str, Any]:
        """
        Envoyer de l'argent via PayTech.

        Parameters
        ----------
        amount : int
            Montant en XOF
        destination_number : str
            Numéro de téléphone destinataire
        service : str
            Service de paiement mobile (ex: "Orange Money Senegal")
        callback_url : str
            URL de callback pour notification
        external_id : str
            Identifiant externe unique

        Returns
        -------
        dict
            Résultat du transfert
        """
        payload = {
            "amount": amount,
            "destination_number": destination_number,
            "service": service,
            "callback_url": callback_url,
            "external_id": external_id,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{TRANSFER_FUND_ENDPOINT}",
                headers=self._get_headers(),
                json=payload,
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_transfer_status(self, id_transfer: str) -> dict[str, Any]:
        """
        Obtenir le statut d'un transfert.

        Parameters
        ----------
        id_transfer : str
            ID du transfert

        Returns
        -------
        dict
            Statut du transfert
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{TRANSFER_STATUS_ENDPOINT}",
                headers=self._get_headers(),
                params={"id_transfer": id_transfer},
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_transfer_history(
        self,
        start_date: str,
        end_date: str,
        page: int = 1,
        search_phone: str = "",
        status_in: str = "pending,failed,success",
    ) -> dict[str, Any]:
        """
        Obtenir l'historique des transferts.

        Parameters
        ----------
        start_date : str
            Date de début (format: YYYY-MM-DD)
        end_date : str
            Date de fin (format: YYYY-MM-DD)
        page : int, optional
            Numéro de page (défaut: 1)
        search_phone : str, optional
            Rechercher par numéro de téléphone
        status_in : str, optional
            Statuts à inclure (défaut: "pending,failed,success")

        Returns
        -------
        dict
            Historique des transferts
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{TRANSFER_HISTORY_ENDPOINT}",
                headers=self._get_headers(),
                params={
                    "start_date": start_date,
                    "end_date": end_date,
                    "page": page,
                    "search_phone": search_phone,
                    "status_in": status_in,
                },
                timeout=30.0,
            )
            response.raise_for_status()
            return response.json()

    async def get_account_info(self) -> dict[str, Any]:
        """
        Obtenir les informations du compte PayTech.

        Returns
        -------
        dict
            Informations du compte (solde, etc.)
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}{ACCOUNT_INFO_ENDPOINT}", headers=self._get_headers(), timeout=30.0
            )
            response.raise_for_status()
            return response.json()

    async def send_sms(self, destination_number: str, sms_content: str) -> dict[str, Any]:
        """
        Envoyer un SMS via PayTech.

        Parameters
        ----------
        destination_number : str
            Numéro de téléphone destinataire (avec indicatif pays)
        sms_content : str
            Contenu du SMS

        Returns
        -------
        dict
            Résultat de l'envoi
        """
        payload = {"destination_number": destination_number, "sms_content": sms_content}

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}{SMS_SEND_ENDPOINT}", headers=self._get_headers(), json=payload, timeout=30.0
            )
            response.raise_for_status()
            return response.json()


# Instance globale du client
paytech_client = PayTechClient()
