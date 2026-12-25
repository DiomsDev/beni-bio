from django.urls import path
from apps.cart import views

app_name = "cart"

urlpatterns = [
    path("", views.cart_detail, name="detail"),
    path("ajouter/", views.cart_add, name="add"),
    path("modifier/<int:variant_id>/", views.cart_update, name="update"),
    path("retirer/<int:variant_id>/", views.cart_remove, name="remove"),
    path("promo/", views.cart_apply_promo, name="apply_promo"),
    path("promo/retirer/", views.cart_remove_promo, name="remove_promo"),
]
