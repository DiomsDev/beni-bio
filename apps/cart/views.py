from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.cart.session_cart import SessionCart
from apps.catalog.models import ProductVariant
from apps.promotions.services import evaluate_promo_code


def cart_detail(request):
    cart = SessionCart(request)
    items = cart.get_items()
    subtotal = cart.get_subtotal_fcfa()
    promo_code_str = cart.get_promo_code()
    promo, discount, promo_msg = evaluate_promo_code(promo_code_str, subtotal)
    if promo_code_str and not promo:
        cart.set_promo_code(None)
    net_subtotal = max(0, subtotal - discount)

    return render(
        request,
        "store/cart.html",
        {
            "items": items,
            "subtotal": subtotal,
            "promo": promo,
            "discount": discount,
            "net_subtotal": net_subtotal,
        },
    )


@require_POST
def cart_add(request):
    variant_id = request.POST.get("variant_id")
    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except (TypeError, ValueError):
        quantity = 1

    variant = get_object_or_404(
        ProductVariant.objects.select_related("product"),
        pk=variant_id,
        product__is_active=True,
    )
    cart = SessionCart(request)
    cart.add(variant.pk, quantity=quantity)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse(
            {
                "ok": True,
                "cart_count": cart.total_items_count(),
                "message": f"{variant.product.name} ({variant.label}) ajouté au panier.",
            }
        )

    messages.success(request, f"{variant.product.name} ({variant.label}) ajouté au panier.")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "catalog:home"
    return redirect(next_url)


@require_POST
def cart_update(request, variant_id):
    cart = SessionCart(request)
    delta = request.POST.get("delta")
    if delta is not None:
        try:
            d = int(delta)
        except ValueError:
            d = 0
        current = int(cart.cart.get(str(variant_id), 0))
        cart.set_quantity(variant_id, current + d)
    else:
        try:
            qty = int(request.POST.get("quantity", 1))
        except ValueError:
            qty = 1
        cart.set_quantity(variant_id, qty)
    return redirect("cart:detail")


@require_POST
def cart_remove(request, variant_id):
    cart = SessionCart(request)
    cart.remove(variant_id)
    messages.info(request, "Article retiré du panier.")
    return redirect("cart:detail")


@require_POST
def cart_apply_promo(request):
    cart = SessionCart(request)
    code = (request.POST.get("code") or "").strip().upper()
    subtotal = cart.get_subtotal_fcfa()
    promo, discount, msg = evaluate_promo_code(code, subtotal)
    if promo:
        cart.set_promo_code(promo.code)
        messages.success(request, f"{msg} (− {discount:,} FCFA)".replace(",", " "))
    else:
        cart.set_promo_code(None)
        messages.error(request, msg or "Code promo invalide.")
    next_url = request.POST.get("next") or "cart:detail"
    return redirect(next_url)


@require_POST
def cart_remove_promo(request):
    cart = SessionCart(request)
    cart.set_promo_code(None)
    messages.info(request, "Code promo retiré.")
    next_url = request.POST.get("next") or "cart:detail"
    return redirect(next_url)
