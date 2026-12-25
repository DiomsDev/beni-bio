"""Routes principales du projet BENI BIO."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = []

# Images envoyées : serveur de développement, ou production si DJANGO_SERVE_MEDIA=True
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns += [
        re_path(
            r"^%s(?P<path>.*)$" % settings.MEDIA_URL.lstrip("/"),
            serve,
            {"document_root": settings.MEDIA_ROOT},
        ),
    ]

urlpatterns += [
    path("django-admin/", admin.site.urls),  # outil technique de secours
    path("panier/", include("apps.cart.urls")),
    path("commande/", include("apps.orders.urls")),
    path("gestion/", include("apps.backoffice.urls")),  # espace des 2 administrateurs
    path("", include("apps.catalog.urls")),  # boutique publique
]
