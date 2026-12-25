from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.cart.session_cart import SessionCart
from apps.orders.forms import CheckoutForm
from apps.orders.models import Order
from apps.orders.services import InsufficientStockError, create_order_from_items
from apps.promotions.services import evaluate_promo_code
from apps.shipping.models import DeliveryZone, FreeShippingConfig


def checkout(request):
    cart = SessionCart(request)
    items = cart.get_items()
    if not items:
        messages.warning(request, "Votre panier est vide. Ajoutez un produit avant de commander.")
        return redirect("catalog:home")

    subtotal = cart.get_subtotal_fcfa()
    promo_code_str = cart.get_promo_code()
    promo, discount, _ = evaluate_promo_code(promo_code_str, subtotal)
    net_subtotal = max(0, subtotal - discount)

    free_cfg = FreeShippingConfig.get_solo()
    zones = DeliveryZone.objects.filter(is_active=True).order_by("display_order", "name")
    zones_json = {
        str(z.pk): {
            "id": z.pk,
            "code": z.code,
            "name": z.name,
            "fee": z.fee_fcfa,
            "payment_rule": z.payment_rule,
            "is_international": z.is_international,
        }
        for z in zones
    }
    free_shipping_json = {
        "is_enabled": free_cfg.is_enabled,
        "threshold": free_cfg.threshold_fcfa,
    }

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = create_order_from_items(
                    items_data=items,
                    customer_name=form.cleaned_data["customer_name"],
                    customer_phone=form.cleaned_data["customer_phone"],
                    delivery_zone=form.cleaned_data["delivery_zone"],
                    delivery_address=form.cleaned_data["delivery_address"],
                    promo_code_str=promo.code if promo else None,
                    payment_method=form.cleaned_data.get("payment_method"),
                    payment_reference=form.cleaned_data.get("payment_reference") or "",
                )
            except (InsufficientStockError, ValueError) as exc:
                messages.error(request, str(exc))
            else:
                cart.clear()
                request.session["last_order_number"] = order.order_number
                messages.success(request, f"Commande {order.order_number} enregistrée avec succès !")
                return redirect("orders:confirmation", order_number=order.order_number)
    else:
        form = CheckoutForm()

    return render(
        request,
        "store/checkout.html",
        {
            "form": form,
            "items": items,
            "subtotal": subtotal,
            "promo": promo,
            "discount": discount,
            "net_subtotal": net_subtotal,
            "zones_json": zones_json,
            "free_shipping_json": free_shipping_json,
        },
    )


def order_confirmation(request, order_number):
    order = get_object_or_404(
        Order.objects.select_related("delivery_zone", "promo_code").prefetch_related("items"),
        order_number=order_number,
    )
    return render(request, "store/order_confirmation.html", {"order": order})
