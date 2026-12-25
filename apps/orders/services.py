from django.db import transaction
from django.db.models import F

from apps.catalog.models import Product
from apps.orders.models import Order, OrderItem
from apps.promotions.services import evaluate_promo_code
from apps.shipping.models import DeliveryZone
from apps.shipping.services import compute_shipping_fee


class InsufficientStockError(Exception):
    pass


@transaction.atomic
def create_order_from_items(
    *,
    items_data: list[dict],
    customer_name: str,
    customer_phone: str,
    delivery_zone: DeliveryZone,
    delivery_address: str,
    promo_code_str: str | None = None,
    payment_method: str | None = None,
    payment_reference: str = "",
) -> Order:
    if not items_data:
        raise ValueError("Le panier est vide.")

    qty_by_product: dict[int, int] = {}
    for row in items_data:
        pid = row["product"].pk
        qty_by_product[pid] = qty_by_product.get(pid, 0) + int(row["quantity"])

    locked_products = {
        p.pk: p
        for p in Product.objects.select_for_update().filter(pk__in=qty_by_product.keys())
    }

    for pid, needed_qty in qty_by_product.items():
        prod = locked_products.get(pid)
        if not prod or not prod.is_active:
            raise InsufficientStockError("Un produit de la commande n'est plus disponible.")
        if prod.stock_quantity < needed_qty:
            raise InsufficientStockError(
                f"Stock insuffisant pour {prod.name} (disponible : {prod.stock_quantity})."
            )

    subtotal_fcfa = sum(
        int(row["unit_price_fcfa"]) * int(row["quantity"]) for row in items_data
    )
    promo, discount_fcfa, _ = evaluate_promo_code(promo_code_str, subtotal_fcfa)
    discounted_subtotal = max(0, subtotal_fcfa - discount_fcfa)

    shipping_fee_fcfa, _ = compute_shipping_fee(delivery_zone, discounted_subtotal)

    if delivery_zone.is_international or shipping_fee_fcfa is None:
        total_fcfa = None
        initial_status = Order.Status.PENDING_SHIPPING_QUOTE
        effective_payment_method = (
            payment_method
            if payment_method and payment_method != Order.PaymentMethod.CASH_ON_DELIVERY
            else Order.PaymentMethod.WAVE
        )
    elif delivery_zone.payment_rule == DeliveryZone.PaymentRule.PAY_BEFORE_SHIPPING:
        total_fcfa = discounted_subtotal + shipping_fee_fcfa
        initial_status = Order.Status.PENDING_PAYMENT
        effective_payment_method = (
            payment_method
            if payment_method and payment_method != Order.PaymentMethod.CASH_ON_DELIVERY
            else Order.PaymentMethod.WAVE
        )
    else:
        total_fcfa = discounted_subtotal + shipping_fee_fcfa
        initial_status = Order.Status.PENDING_CONFIRMATION
        effective_payment_method = Order.PaymentMethod.CASH_ON_DELIVERY

    order = Order.objects.create(
        customer_name=customer_name.strip(),
        customer_phone=customer_phone.strip(),
        delivery_zone=delivery_zone,
        delivery_address=delivery_address.strip(),
        subtotal_fcfa=subtotal_fcfa,
        discount_fcfa=discount_fcfa,
        shipping_fee_fcfa=shipping_fee_fcfa,
        total_fcfa=total_fcfa,
        promo_code=promo,
        payment_method=effective_payment_method,
        payment_reference=payment_reference.strip(),
        payment_validated=False,
        status=initial_status,
    )

    for row in items_data:
        variant = row["variant"]
        product = locked_products[row["product"].pk]
        qty = int(row["quantity"])
        OrderItem.objects.create(
            order=order,
            product=product,
            variant=variant,
            product_name_snapshot=product.name,
            variant_label_snapshot=variant.label,
            unit_price_fcfa_snapshot=int(row["unit_price_fcfa"]),
            quantity=qty,
        )

    for pid, needed_qty in qty_by_product.items():
        Product.objects.filter(pk=pid).update(
            stock_quantity=F("stock_quantity") - needed_qty
        )

    if promo:
        promo.times_used = F("times_used") + 1
        promo.save(update_fields=["times_used"])

    return order


@transaction.atomic
def transition_order_status(order: Order, new_status: str) -> Order:
    valid_statuses = {choice for choice, _ in Order.Status.choices}
    if new_status not in valid_statuses:
        raise ValueError("Statut de commande invalide.")

    previous_status = order.status
    if previous_status == new_status:
        return order

    if new_status == Order.Status.CANCELLED and previous_status != Order.Status.CANCELLED:
        qty_by_product: dict[int, int] = {}
        for item in order.items.select_related("product").all():
            if item.product_id:
                qty_by_product[item.product_id] = qty_by_product.get(item.product_id, 0) + item.quantity
        for pid, qty in qty_by_product.items():
            Product.objects.filter(pk=pid).update(
                stock_quantity=F("stock_quantity") + qty
            )

    order.status = new_status
    order.save(update_fields=["status", "updated_at"])
    return order


@transaction.atomic
def validate_order_payment(order: Order, payment_reference: str | None = None) -> Order:
    if payment_reference is not None and payment_reference.strip():
        order.payment_reference = payment_reference.strip()
    order.payment_validated = True
    if order.status == Order.Status.PENDING_PAYMENT:
        order.status = Order.Status.CONFIRMED
    order.save(update_fields=["payment_reference", "payment_validated", "status", "updated_at"])
    return order
