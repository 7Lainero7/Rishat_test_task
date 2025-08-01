from decimal import Decimal

import stripe
from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET

from stripe_app.models import Item, Order

stripe.api_key = settings.STRIPE_SECRET_KEY


@csrf_exempt
def buy_item(request, item_id):
    try:
        item = Item.objects.get(id=item_id)
    except Item.DoesNotExist:
        return JsonResponse({"error": "Item not found"}, status=404)

    amount = int(item.price * Decimal("100"))  # Stripe expects amount in cents

    intent = stripe.PaymentIntent.create(
        amount=amount,
        currency=item.currency,
        description=f"Purchase of {item.name}",
        automatic_payment_methods={"enabled": True},
        metadata={"item_id": item.id},
    )

    return JsonResponse(
        {
            "client_secret": intent.client_secret,
            "payment_intent_id": intent.id,
            "amount": amount,
            "currency": item.currency,
        }
    )


@csrf_exempt
def buy_order(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return JsonResponse({"error": "Order not found"}, status=404)

    try:
        order.full_clean()  # Validate currency consistency
    except ValidationError as e:
        return JsonResponse({"error": str(e)}, status=400)

    amount = int(order.total_amount() * Decimal("100"))
    currency = order.currency()

    intent = stripe.PaymentIntent.create(
        amount=amount,
        currency=currency,
        description=f"Order #{order.id}",
        automatic_payment_methods={"enabled": True},
        metadata={"order_id": order.id},
    )

    order.stripe_payment_intent_id = intent.id
    order.stripe_client_secret = intent.client_secret
    order.save()

    return JsonResponse(
        {
            "client_secret": intent.client_secret,
            "payment_intent_id": intent.id,
            "amount": amount,
            "currency": currency,
        }
    )


@require_GET
def item_page(request, item_id):
    try:
        item = Item.objects.get(id=item_id)
    except Item.DoesNotExist as err:
        raise Http404("Item not found") from err

    return render(request, "item_page.html", {
        "item": item,
        "stripe_public_key": settings.STRIPE_PUBLISHABLE_KEY,
    })


@require_GET
def order_page(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist as err:
        raise Http404("Order not found") from err

    return render(request, "order_page.html", {
        "order": order,
        "stripe_public_key": settings.STRIPE_PUBLISHABLE_KEY,
    })
