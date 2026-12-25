from django.urls import path
from apps.backoffice import views

app_name = "backoffice"

urlpatterns = [
    path("connexion/", views.login_view, name="login"),
    path("deconnexion/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("commandes/", views.orders_list, name="orders_list"),
    path("commandes/<int:pk>/statut/", views.order_change_status, name="order_change_status"),
    path("commandes/<int:pk>/valider-paiement/", views.order_validate_payment, name="order_validate_payment"),
    path("commandes/<int:pk>/frais-livraison/", views.order_set_shipping_fee, name="order_set_shipping_fee"),
    path("commandes/<int:pk>/facture/", views.order_invoice, name="order_invoice"),
    path("produits/", views.products_list, name="products_list"),
    path("produits/nouveau/", views.product_create, name="product_create"),
    path("produits/<int:pk>/modifier/", views.product_edit, name="product_edit"),
    path("produits/<int:pk>/supprimer/", views.product_delete, name="product_delete"),
    path("categories/", views.categories_list, name="categories_list"),
    path("stocks/", views.stock_list, name="stock_list"),
    path("livraisons/", views.delivery_settings, name="delivery_settings"),
    path("promotions/", views.promos_list, name="promos_list"),
    path("promotions/<int:pk>/basculer/", views.promo_toggle, name="promo_toggle"),
    path("clients/", views.customers_list, name="customers_list"),
    path("statistiques/", views.stats_view, name="stats"),
]
