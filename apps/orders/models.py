from django.db import models


class Order(models.Model):
    class PaymentMethod(models.TextChoices):
        CASH_ON_DELIVERY = "cash_on_delivery", "À la livraison"
        WAVE = "wave", "Wave"
        ORANGE_MONEY = "orange_money", "Orange Money"
        MTN_MONEY = "mtn_money", "MTN Money"
        WESTERN_UNION = "western_union", "Western Union"
        OTHER_LOCAL = "other_local", "Autre moyen disponible dans ma localité"

    class Status(models.TextChoices):
        PENDING_SHIPPING_QUOTE = (
            "pending_shipping_quote",
            "En attente des frais de livraison",
        )
        PENDING_PAYMENT = "pending_payment", "En attente de paiement"
        PENDING_CONFIRMATION = "pending_confirmation", "À confirmer"
        CONFIRMED = "confirmed", "Confirmée"
        PREPARING = "preparing", "En préparation"
        OUT_FOR_DELIVERY = "out_for_delivery", "En livraison"
        DELIVERED = "delivered", "Livrée"
        CANCELLED = "cancelled", "Annulée"

    order_number = models.CharField(max_length=30, unique=True, editable=False)
    customer_name = models.CharField(max_length=150)
    customer_phone = models.CharField(max_length=40)
    delivery_zone = models.ForeignKey(
        "shipping.DeliveryZone", on_delete=models.PROTECT, related_name="orders"
    )
    delivery_address = models.TextField()

    subtotal_fcfa = models.PositiveIntegerField()
    discount_fcfa = models.PositiveIntegerField(default=0)
    shipping_fee_fcfa = models.PositiveIntegerField(null=True, blank=True)
    total_fcfa = models.PositiveIntegerField(null=True, blank=True)

    promo_code = models.ForeignKey(
        "promotions.PromoCode",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    payment_method = models.CharField(
        max_length=30,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH_ON_DELIVERY,
    )
    payment_reference = models.CharField(max_length=120, blank=True)
    payment_validated = models.BooleanField(default=False)
    status = models.CharField(
        max_length=35,
        choices=Status.choices,
        default=Status.PENDING_CONFIRMATION,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.order_number:
            self.order_number = f"BB-{self.pk:04d}"
            Order.objects.filter(pk=self.pk).update(order_number=self.order_number)

    def __str__(self):
        return f"{self.order_number} — {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(
        "catalog.Product", on_delete=models.SET_NULL, null=True, blank=True
    )
    variant = models.ForeignKey(
        "catalog.ProductVariant", on_delete=models.SET_NULL, null=True, blank=True
    )
    product_name_snapshot = models.CharField(max_length=180)
    variant_label_snapshot = models.CharField(max_length=120)
    unit_price_fcfa_snapshot = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()

    @property
    def line_total_fcfa(self) -> int:
        return self.unit_price_fcfa_snapshot * self.quantity

    def __str__(self):
        return f"{self.product_name_snapshot} ({self.variant_label_snapshot}) x{self.quantity}"
