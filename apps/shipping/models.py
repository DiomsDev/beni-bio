from django.db import models


class DeliveryZone(models.Model):
    class PaymentRule(models.TextChoices):
        PAY_ON_DELIVERY = "pay_on_delivery", "Paiement à la livraison"
        PAY_BEFORE_SHIPPING = "pay_before_shipping", "Paiement avant envoi"

    code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=140, unique=True)
    fee_fcfa = models.PositiveIntegerField(null=True, blank=True)
    payment_rule = models.CharField(
        max_length=25,
        choices=PaymentRule.choices,
        default=PaymentRule.PAY_ON_DELIVERY,
    )
    is_international = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name = "Zone de livraison"
        verbose_name_plural = "Zones de livraison"

    def __str__(self):
        return self.name


class FreeShippingConfig(models.Model):
    is_enabled = models.BooleanField(default=False)
    threshold_fcfa = models.PositiveIntegerField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuration livraison gratuite"
        verbose_name_plural = "Configurations livraison gratuite"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def is_applicable(self, discounted_subtotal_fcfa: int) -> bool:
        return (
            self.is_enabled
            and self.threshold_fcfa is not None
            and self.threshold_fcfa > 0
            and discounted_subtotal_fcfa >= self.threshold_fcfa
        )

    def __str__(self):
        if self.is_enabled and self.threshold_fcfa:
            return f"Activée dès {self.threshold_fcfa} FCFA"
        return "Désactivée"
