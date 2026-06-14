from django.shortcuts import render
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Order

from .services.mercadopago_service import create_preference
# para el servicio de MP
from payments.services.mercadopago_service import sdk


@csrf_exempt
def create_payment(request):

    if request.method != 'POST':
        return JsonResponse(
            {
                'message':
                    'Method not allowed'
            },
            status=405,
        )

    body = json.loads(request.body)

    order = Order.objects.create(
        product_name=body['product_name'],
        amount= body['amount'],
        status='pending',
    )

    preference = create_preference(order)
    order.preference_id = preference["id"]
    order.save()

    return JsonResponse({
        'success': True,
        'order_id': order.id,
        'status': order.status,
        'checkout_url':
            preference[
                'sandbox_init_point'
            ],
    })



def get_order_status(
    request,
    order_id,
):

    order = get_object_or_404(
        Order,
        id=order_id,
    )

    return JsonResponse({
        'success': True,
        'order_id': order.id,
        'status': order.status,
    })




def mp_me(request):
    return JsonResponse(
        sdk.user().get()["response"]
    )




## controla el resultado final desde MP. Segun esto se guarda en BD...
@csrf_exempt
def payment_webhook(request):

    print("\n====================")
    print("WEBHOOK RECIBIDO")
    print("====================")

    payment_id = request.GET.get("data.id")


    payment_id = (
        request.GET.get("data.id")
        or request.GET.get("id")
    )

    topic = (
        request.GET.get("type")
        or request.GET.get("topic")
    )

    print("PAYMENT_ID:", payment_id)
    print("TOPIC:", topic)

    if topic != "payment":
        return JsonResponse({"received": True})


    payment = sdk.payment().get(payment_id)

    if payment["status"] != 200:
        print("Error consultando pago")
        return JsonResponse({"received": True})

    payment_data = payment["response"]
    print(payment_data)
    

    external_reference = payment_data.get(
        "external_reference"
    )

    if not external_reference:
        print("Sin external_reference")
        return JsonResponse({"received": True})

    try:
        order = Order.objects.get(
            id=int(external_reference)
        )

        if payment_data["status"] == "approved":
            order.status = "paid"
            order.save()

            print(
                f"Orden {order.id} marcada como paid"
            )

    except Order.DoesNotExist:
        print(
            f"Orden {external_reference} no encontrada"
        )

    return JsonResponse({
        "received": True
    })





'''
@csrf_exempt
def payment_webhook(request):

    print("\n====================")
    print("WEBHOOK RECIBIDO")
    print("====================")

    print("METHOD:", request.method)

    print("GET:")
    print(dict(request.GET))

    print("BODY:")
    print(request.body.decode(
        "utf-8",
        errors="ignore"
    ))

    return JsonResponse({
        "received": True
    })
'''

'''
# version v0 para probar la api en postman
@csrf_exempt
def create_payment(request):
    if request.method != 'POST':
        return JsonResponse(
            {
                'message': 'Method not allowed'
            },
            status=405
        )

    body = json.loads(request.body)

    order = Order.objects.create(
        product_name= body['product_name'],
        amount= body['amount'],
        status='pending'
    )

    return JsonResponse({
        'success': True,
        'order_id': order.id,
        'status': order.status,
    })


'''