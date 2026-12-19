import json
from datetime import datetime, timezone as dt_timezone

from django.conf import settings
from google.oauth2 import service_account
from googleapiclient.discovery import build
import time
from googleapiclient.errors import HttpError
import logging

GOOGLE_PLAY_SCOPES = [
    "https://www.googleapis.com/auth/androidpublisher"
]

logger = logging.getLogger(__name__)



def get_google_play_service():
    """Create an authenticated Google Play Developer API client."""

    credentials_json = settings.GOOGLE_PLAY_SERVICE_ACCOUNT_JSON

    if not credentials_json:
        raise ValueError(
            "Google Play service account credentials are not configured."
        )

    credentials_info = json.loads(credentials_json)

    credentials = service_account.Credentials.from_service_account_info(
        credentials_info,
        scopes=GOOGLE_PLAY_SCOPES,
    )

    return build(
        "androidpublisher",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )





def verify_product_purchase(product_id, purchase_token):
    """Verify a one-time product purchase with Google Play."""

    service = get_google_play_service()

    purchase = None
    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            purchase = (
                service.purchases()
                .products()
                .get(
                    packageName=settings.GOOGLE_PLAY_PACKAGE_NAME,
                    productId=product_id,
                    token=purchase_token,
                )
                .execute()
            )
            break

        except HttpError as exc:
            if exc.resp.status not in [429, 500, 502, 503]:
                raise

            if attempt == max_attempts - 1:
                raise

            wait_seconds = 2 ** (attempt + 1)

            logger.warning(
                "Temporary Google Play verification error: HTTP %s. "
                "Retrying in %s seconds (attempt %s/%s).",
                exc.resp.status,
                wait_seconds,
                attempt + 1,
                max_attempts,
            )

            time.sleep(wait_seconds)

    # Log the successful Google response without exposing the purchase token.
    logger.info(
        "Google Play verification response: "
        "Requested product: %s, Returned product: %s, "
        "Purchase state: %s, Consumption state: %s, "
        "Acknowledgement state: %s, Region: %s",
        product_id,
        purchase.get("productId"),
        purchase.get("purchaseState"),
        purchase.get("consumptionState"),
        purchase.get("acknowledgementState"),
        purchase.get("regionCode"),
    )

    # Google may omit productId from its response.
    # Only reject the purchase if Google actually returns a different ID.
    returned_product_id = purchase.get("productId")

    if returned_product_id and returned_product_id != product_id:
        logger.error(
            "Google Play product ID mismatch. Requested: %s, Returned: %s",
            product_id,
            returned_product_id,
        )

        return {
            "verified": False,
            "purchase": purchase,
        }

    # Google purchaseState: 0 = purchased, 1 = canceled, 2 = pending.
    if purchase.get("purchaseState") != 0:
        logger.warning(
            "Google Play purchase is not in purchased state. "
            "Product ID: %s, Purchase state: %s",
            product_id,
            purchase.get("purchaseState"),
        )

        return {
            "verified": False,
            "purchase": purchase,
        }

    purchase_time = purchase.get("purchaseTimeMillis")

    purchased_at = None

    if purchase_time:
        purchased_at = datetime.fromtimestamp(
            int(purchase_time) / 1000,
            tz=dt_timezone.utc,
        )

    return {
        "verified": True,
        "purchase": purchase,
        "order_id": purchase.get("orderId"),
        "region_code": purchase.get("regionCode"),
        "purchased_at": purchased_at,
    }








def consume_google_play_purchase(product_id, purchase_token):
    """Consume a verified Google Play purchase if it hasn't been consumed."""

    service = get_google_play_service()

    # First check the current purchase and consumption state.
    purchase = (
        service.purchases()
        .products()
        .get(
            packageName=settings.GOOGLE_PLAY_PACKAGE_NAME,
            productId=product_id,
            token=purchase_token,
        )
        .execute()
    )

    # Log Google's response without exposing the purchase token.
    logger.info(
        "Google Play consumption check: "
        "Requested product: %s, Returned product: %s, "
        "Purchase state: %s, Consumption state: %s",
        product_id,
        purchase.get("productId"),
        purchase.get("purchaseState"),
        purchase.get("consumptionState"),
    )

    # Google may omit productId from its response.
    # Only reject an explicitly different product ID.
    returned_product_id = purchase.get("productId")

    if returned_product_id and returned_product_id != product_id:
        raise ValueError(
            "Google Play returned a different product ID."
        )

    if purchase.get("purchaseState") != 0:
        raise ValueError(
            "Purchase is not in a completed state."
        )

    consumption_state = purchase.get("consumptionState")

    # Google has already consumed this purchase.
    if consumption_state == 1:
        logger.info(
            "Google Play purchase already consumed. Product ID: %s",
            product_id,
        )
        return True

    # Reject an unexpected or missing consumption state.
    if consumption_state != 0:
        raise ValueError(
            "Unable to determine Google Play consumption state."
        )

    # Consume only if it hasn't already been consumed.
    service.purchases().products().consume(
        packageName=settings.GOOGLE_PLAY_PACKAGE_NAME,
        productId=product_id,
        token=purchase_token,
    ).execute()

    logger.info(
        "Google Play purchase successfully consumed. Product ID: %s",
        product_id,
    )

    return True
