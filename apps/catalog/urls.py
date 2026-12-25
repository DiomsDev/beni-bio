from django.urls import path
from apps.catalog import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("produit/<slug:slug>/", views.product_detail, name="product_detail"),
]
