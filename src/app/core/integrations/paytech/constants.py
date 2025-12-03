"""PayTech integration constants and configurations."""

# PayTech API Base URL
PAYTECH_BASE_URL = "https://paytech.sn/api"

# API Endpoints
PAYMENT_REQUEST_ENDPOINT = "/payment/request-payment"
PAYMENT_STATUS_ENDPOINT = "/payment/get-status"
PAYMENT_REFUND_ENDPOINT = "/payment/refund-payment"

TRANSFER_FUND_ENDPOINT = "/transfer/transferFund"
TRANSFER_STATUS_ENDPOINT = "/transfer/get-status"
TRANSFER_HISTORY_ENDPOINT = "/transfer/get-history"
ACCOUNT_INFO_ENDPOINT = "/transfer/get-account-info"

SMS_SEND_ENDPOINT = "/sms/sms_api"

# Payment Methods (Target Payment)
PAYMENT_METHODS = [
    "Orange Money",
    "Orange Money CI",
    "Orange Money ML",
    "Mtn Money CI",
    "Moov Money CI",
    "Moov Money ML",
    "Wave",
    "Wave CI",
    "Wizall",
    "Carte Bancaire",
    "Emoney",
    "Tigo Cash",
    "Free Money",
    "Moov Money BJ",
    "Mtn Money BJ",
]

# Mobile Money Services
MOBILE_MONEY_SERVICES = {
    "senegal": [
        "Orange Money Senegal",
        "Wave Senegal",
        "Free Money",
        "Wizall",
    ],
    "cote_ivoire": [
        "Orange Money CI",
        "Wave CI",
        "Mtn Money CI",
        "Moov Money CI",
    ],
    "mali": [
        "Orange Money ML",
        "Moov Money ML",
    ],
    "benin": [
        "Moov Money BJ",
        "Mtn Money BJ",
    ],
}

# Webhook Event Types
WEBHOOK_EVENT_TYPES = {
    "SALE_COMPLETE": "sale_complete",
    "TRANSFER_SUCCESS": "transfer_success",
    "TRANSFER_FAILED": "transfer_failed",
    "REFUND_COMPLETE": "refund_complete",
}

# Transfer States
TRANSFER_STATES = {
    "PENDING": "pending",
    "SUCCESS": "success",
    "FAILED": "failed",
}

# Payment Status
PAYMENT_STATUS = {
    "PENDING": "pending",
    "COMPLETED": "completed",
    "CANCELLED": "cancelled",
    "FAILED": "failed",
    "REFUNDED": "refunded",
}

# Currency
CURRENCY_XOF = "XOF"

# Environments
ENV_PRODUCTION = "prod"
ENV_TEST = "test"
