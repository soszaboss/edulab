from fastcrud import FastCRUD

from ...models.thinkific.webhook import ThinkificWebhook
from ...schemas.thinkific.webhook import ThinkificWebhookCreate, ThinkificWebhookRead, ThinkificWebhookUpdate

# Note: Webhooks don't have soft delete, so we use a simpler FastCRUD pattern
CRUDThinkificWebhook = FastCRUD[
    ThinkificWebhook,
    ThinkificWebhookCreate,
    ThinkificWebhookUpdate,
    ThinkificWebhookUpdate,  # Same as update
    ThinkificWebhookUpdate,  # No soft delete for webhooks
    ThinkificWebhookRead,
]
