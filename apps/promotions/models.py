from django.db import models
from django.utils import timezone


class PromoCode(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "percent", "Pourcentage"
        FIXED = "fixed", "Montant fixe FCFA"

    code = models.CharField(max_length=40, unique=True)
    discount_type = models.CharField(
        max_length=10, choices=DiscountType.choices, default=DiscountType.PERCENT
    )
    discount_value = models.PositiveIntegerField()
    min_subtotal_fcfa = models.PositiveIntegerField(null=True, blank=True)
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_until = models.DateTimeField(null=True, blank=True)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    times_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "Code promo"
        verbose_name_plural = "Codes promo"

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def is_valid_for_subtotal(self, subtotal_fcfa: int) -> tuple[bool, str]:
        now = timezone.now()
        if not self.is_active:
            return False, "Ce code promo n'est plus actif."
        if self.valid_from and now < self.valid_from:
            return False, "Ce code promo n'est pas encore valide."
        if self.valid_until and now > self.valid_until:
            return False, "Ce code promo a expiré."
        if self.usage_limit is not None and self.times_used >= self.usage_limit:
            return False, "La limite d'utilisation de ce code promo est atteinte."
        if self.min_subtotal_fcfa and subtotal_fcfa < self.min_subtotal_fcfa:
            return (
                False,
                f"Montant minimum requis : {self.min_subtotal_fcfa:,} FCFA.",
            )
        return True, ""

    def compute_discount(self, subtotal_fcfa: int) -> int:
        if self.discount_type == self.DiscountType.PERCENT:
            raw = round(subtotal_fcfa * (self.discount_value / 100))
        else:
            raw = self.discount_value
        return min(raw, subtotal_fcfa)

    def __str__(self):
        return self.code
