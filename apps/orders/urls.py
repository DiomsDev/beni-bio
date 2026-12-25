from django.urls import path
from apps.orders import views

app_name = "orders"

urlpatterns = [
    path("", views.checkout, name="checkout"),
    path("confirmation/<str:order_number>/", views.order_confirmation, name="confirmation"),
]
