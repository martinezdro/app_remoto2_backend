import mercadopago

from django.conf import settings
sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)


def create_preference(order):
    preference_data = {
        "items": [
            {
                "title": order.product_name,
                "quantity": 1,
                "unit_price": float(order.amount),
            }
        ],
        
        "external_reference": str(order.id),

        "payer": {
            "email": "test_user_2823251268781309535@testuser.com"
        },

        "notification_url": "https://keenly-circling-pureblood.ngrok-free.dev/payments/webhook/",

    }

    result = sdk.preference().create(
        preference_data
    )

    return result["response"]