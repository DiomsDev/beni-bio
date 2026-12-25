from django.contrib import admin
from apps.orders.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product_name_snapshot", "variant_label_snapshot", "unit_price_fcfa_snapshot", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "customer_name", "delivery_zone", "total_fcfa", "payment_method", "payment_validated", "status", "created_at")
    list_filter = ("status", "payment_method", "payment_validated", "delivery_zone")
    search_fields = ("order_number", "customer_name", "customer_phone", "payment_reference")
    inlines = [OrderItemInline]
