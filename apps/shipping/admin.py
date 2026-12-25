from django.contrib import admin
from apps.shipping.models import DeliveryZone, FreeShippingConfig


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "fee_fcfa", "payment_rule", "is_international", "is_active")
    list_filter = ("payment_rule", "is_international", "is_active")


@admin.register(FreeShippingConfig)
class FreeShippingConfigAdmin(admin.ModelAdmin):
    list_display = ("is_enabled", "threshold_fcfa", "updated_at")
