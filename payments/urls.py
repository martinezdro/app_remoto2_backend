from django.urls import path
from .views import (create_payment, get_order_status, payment_webhook, mp_me)

urlpatterns = [
    path('create/', create_payment),
    path('status/<int:order_id>/', get_order_status),
    path('webhook/',payment_webhook),

    path("mp/me/",mp_me),  
]