from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from django.db.models import Count, F, Max, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.backoffice.forms import (
    CategoryForm,
    DeliveryZoneForm,
    FreeShippingConfigForm,
    ProductForm,
    ProductVariantFormSet,
    PromoCodeForm,
)
from apps.backoffice.permissions import staff_required
from apps.catalog.models import Category, Product
from apps.orders.models import Order, OrderItem
from apps.orders.services import transition_order_status, validate_order_payment
from apps.promotions.models import PromoCode
from apps.shipping.models import DeliveryZone, FreeShippingConfig


def login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("backoffice:dashboard")

    if request.method == "POST":
        username = (request.POST.get("username") or "").strip()
        password = request.POST.get("password") or ""
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next") or "backoffice:dashboard"
            return redirect(next_url)
        messages.error(request, "Identifiants invalides ou accès non autorisé.")

    return render(request, "backoffice/login.html", {"next": request.GET.get("next", "")})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté de l'espace gestion.")
    return redirect("catalog:home")


@staff_required
def dashboard(request):
    today = timezone.localdate()
    orders_qs = Order.objects.select_related("delivery_zone")
    orders_today = orders_qs.filter(created_at__date=today).count()
    total_orders = orders_qs.count()
    revenue = (
        orders_qs.exclude(status=Order.Status.CANCELLED)
        .exclude(total_fcfa__isnull=True)
        .aggregate(total=Sum("total_fcfa"))["total"]
        or 0
    )
    active_products = Product.objects.filter(is_active=True).count()
    low_stock_products = Product.objects.filter(
        is_active=True, stock_quantity__lte=F("low_stock_threshold")
    ).order_by("stock_quantity")

    waiting_orders = orders_qs.filter(
        status__in=[Order.Status.PENDING_PAYMENT, Order.Status.PENDING_SHIPPING_QUOTE]
    )[:10]
    recent_orders = orders_qs[:6]

    return render(
        request,
        "backoffice/dashboard.html",
        {
            "active_nav": "dashboard",
            "page_title": "Tableau de bord",
            "orders_today": orders_today,
            "total_orders": total_orders,
            "revenue": revenue,
            "active_products": active_products,
            "low_stock_products": low_stock_products,
            "waiting_orders": waiting_orders,
            "recent_orders": recent_orders,
        },
    )


@staff_required
def orders_list(request):
    status_filter = (request.GET.get("status") or "").strip()
    orders = Order.objects.select_related("delivery_zone", "promo_code").prefetch_related("items")
    if status_filter:
        orders = orders.filter(status=status_filter)

    return render(
        request,
        "backoffice/orders_list.html",
        {
            "active_nav": "orders",
            "page_title": "Commandes",
            "orders": orders,
            "status_choices": Order.Status.choices,
            "status_filter": status_filter,
        },
    )


@staff_required
@require_POST
def order_change_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("status")
    try:
        transition_order_status(order, new_status)
        messages.success(
            request, f"Commande {order.order_number} passée au statut « {order.get_status_display()} »."
        )
    except ValueError as exc:
        messages.error(request, str(exc))
    return redirect("backoffice:orders_list")


@staff_required
@require_POST
def order_validate_payment(request, pk):
    order = get_object_or_404(Order, pk=pk)
    ref = request.POST.get("payment_reference")
    validate_order_payment(order, payment_reference=ref)
    messages.success(request, f"Paiement validé pour la commande {order.order_number}.")
    return redirect("backoffice:orders_list")


@staff_required
@require_POST
def order_set_shipping_fee(request, pk):
    order = get_object_or_404(Order, pk=pk)
    try:
        fee = int(request.POST.get("shipping_fee_fcfa", ""))
        if fee < 0:
            raise ValueError()
    except ValueError:
        messages.error(request, "Veuillez saisir des frais de livraison valides (entier positif).")
        return redirect("backoffice:orders_list")

    net_subtotal = max(0, order.subtotal_fcfa - order.discount_fcfa)
    order.shipping_fee_fcfa = fee
    order.total_fcfa = net_subtotal + fee
    if order.status == Order.Status.PENDING_SHIPPING_QUOTE:
        order.status = Order.Status.PENDING_PAYMENT
    order.save(update_fields=["shipping_fee_fcfa", "total_fcfa", "status", "updated_at"])
    messages.success(
        request,
        f"Frais internationaux enregistrés pour {order.order_number} (Total : {order.total_fcfa:,} FCFA).".replace(",", " "),
    )
    return redirect("backoffice:orders_list")


@staff_required
def order_invoice(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("delivery_zone", "promo_code").prefetch_related("items"),
        pk=pk,
    )
    return render(request, "backoffice/invoice_print.html", {"order": order})


@staff_required
def products_list(request):
    q = (request.GET.get("q") or "").strip()
    category_filter = (request.GET.get("category") or "").strip()
    if not category_filter.isdigit():
        category_filter = ""

    stock_filter = (request.GET.get("stock") or "").strip()
    if stock_filter not in {"low", "out"}:
        stock_filter = ""

    sort_by = (request.GET.get("sort") or "name").strip()
    sort_options = {
        "name": "name",
        "category": "category__name",
        "stock": "stock_quantity",
    }
    if sort_by not in sort_options:
        sort_by = "name"

    products = Product.objects.select_related("category").prefetch_related("variants")
    if q:
        products = products.filter(name__icontains=q)
    if category_filter:
        products = products.filter(category_id=category_filter)
    if stock_filter == "low":
        products = products.filter(stock_quantity__lte=F("low_stock_threshold"))
    elif stock_filter == "out":
        products = products.filter(stock_quantity=0)

    products = products.order_by(sort_options[sort_by], "name")
    paginator = Paginator(products, 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "backoffice/products_list.html",
        {
            "active_nav": "products",
            "page_title": "Produits",
            "products": page_obj.object_list,
            "page_obj": page_obj,
            "total_products": Product.objects.count(),
            "categories": Category.objects.order_by("name"),
            "q": q,
            "category_filter": category_filter,
            "stock_filter": stock_filter,
            "sort_by": sort_by,
        },
    )


@staff_required
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        formset = ProductVariantFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            product = form.save()
            formset.instance = product
            formset.save()
            messages.success(request, f"Produit « {product.name} » créé.")
            return redirect("backoffice:products_list")
    else:
        form = ProductForm()
        formset = ProductVariantFormSet()

    return render(
        request,
        "backoffice/product_form.html",
        {
            "active_nav": "products",
            "page_title": "Nouveau produit",
            "form": form,
            "formset": formset,
        },
    )


@staff_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        formset = ProductVariantFormSet(request.POST, instance=product)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, f"Produit « {product.name} » mis à jour.")
            return redirect("backoffice:products_list")
    else:
        form = ProductForm(instance=product)
        formset = ProductVariantFormSet(instance=product)

    return render(
        request,
        "backoffice/product_form.html",
        {
            "active_nav": "products",
            "page_title": f"Modifier — {product.name}",
            "form": form,
            "formset": formset,
            "product": product,
        },
    )


@staff_required
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    name = product.name
    product.delete()
    messages.info(request, f"Produit « {name} » supprimé.")
    return redirect("backoffice:products_list")


@staff_required
def categories_list(request):
    categories = Category.objects.annotate(products_count=Count("products")).order_by("display_order", "name")
    if request.method == "POST":
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            cat = form.save()
            messages.success(request, f"Catégorie « {cat.name} » ajoutée.")
            return redirect("backoffice:categories_list")
    else:
        form = CategoryForm()

    return render(
        request,
        "backoffice/categories_list.html",
        {
            "active_nav": "categories",
            "page_title": "Catégories",
            "categories": categories,
            "form": form,
        },
    )


@staff_required
def stock_list(request):
    if request.method == "POST":
        prod = get_object_or_404(Product, pk=request.POST.get("product_id"))
        try:
            qty = max(0, int(request.POST.get("stock_quantity", prod.stock_quantity)))
            threshold = max(0, int(request.POST.get("low_stock_threshold", prod.low_stock_threshold)))
        except ValueError:
            messages.error(request, "Valeurs de stock invalides.")
        else:
            prod.stock_quantity = qty
            prod.low_stock_threshold = threshold
            prod.save(update_fields=["stock_quantity", "low_stock_threshold"])
            messages.success(request, f"Stock mis à jour pour « {prod.name} ».")
        return redirect("backoffice:stock_list")

    products = Product.objects.select_related("category").order_by("stock_quantity", "name")
    return render(
        request,
        "backoffice/stock_list.html",
        {
            "active_nav": "stock",
            "page_title": "Stocks",
            "products": products,
        },
    )


@staff_required
def delivery_settings(request):
    free_cfg = FreeShippingConfig.get_solo()
    zones = DeliveryZone.objects.all().order_by("display_order", "name")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "free_shipping":
            free_form = FreeShippingConfigForm(request.POST, instance=free_cfg)
            if free_form.is_valid():
                free_form.save()
                messages.success(request, "Paramètre de livraison gratuite enregistré.")
                return redirect("backoffice:delivery_settings")
        elif action == "update_zone":
            zone = get_object_or_404(DeliveryZone, pk=request.POST.get("zone_id"))
            raw_fee = (request.POST.get("fee_fcfa") or "").strip()
            if zone.is_international or raw_fee == "":
                zone.fee_fcfa = None if zone.is_international else zone.fee_fcfa
            else:
                try:
                    zone.fee_fcfa = max(0, int(raw_fee))
                except ValueError:
                    messages.error(request, "Montant de frais invalide.")
                    return redirect("backoffice:delivery_settings")
            zone.save(update_fields=["fee_fcfa"])
            messages.success(request, f"Frais mis à jour pour {zone.name}.")
            return redirect("backoffice:delivery_settings")
    else:
        free_form = FreeShippingConfigForm(instance=free_cfg)

    return render(
        request,
        "backoffice/delivery_settings.html",
        {
            "active_nav": "delivery",
            "page_title": "Livraisons",
            "zones": zones,
            "free_form": free_form,
            "free_cfg": free_cfg,
        },
    )


@staff_required
def promos_list(request):
    promos = PromoCode.objects.all()
    if request.method == "POST":
        form = PromoCodeForm(request.POST)
        if form.is_valid():
            p = form.save()
            messages.success(request, f"Code promo {p.code} créé.")
            return redirect("backoffice:promos_list")
    else:
        form = PromoCodeForm()

    return render(
        request,
        "backoffice/promos_list.html",
        {
            "active_nav": "promos",
            "page_title": "Promotions",
            "promos": promos,
            "form": form,
        },
    )


@staff_required
@require_POST
def promo_toggle(request, pk):
    promo = get_object_or_404(PromoCode, pk=pk)
    promo.is_active = not promo.is_active
    promo.save(update_fields=["is_active"])
    messages.info(request, f"Code {promo.code} {'activé' if promo.is_active else 'désactivé'}.")
    return redirect("backoffice:promos_list")


@staff_required
def customers_list(request):
    customers = (
        Order.objects.values("customer_name", "customer_phone", "delivery_zone__name")
        .annotate(
            orders_count=Count("id"),
            total_spent=Sum("total_fcfa"),
            last_order_date=Max("created_at"),
        )
        .order_by("-last_order_date")
    )
    return render(
        request,
        "backoffice/customers_list.html",
        {
            "active_nav": "customers",
            "page_title": "Clients",
            "customers": customers,
        },
    )


@staff_required
def stats_view(request):
    today = timezone.localdate()
    period_start = today - timedelta(days=29)
    valid_orders = Order.objects.exclude(status=Order.Status.CANCELLED)
    total_revenue = (
        valid_orders.exclude(total_fcfa__isnull=True).aggregate(s=Sum("total_fcfa"))["s"] or 0
    )
    total_orders = valid_orders.count()

    top_products = list(
        OrderItem.objects.exclude(order__status=Order.Status.CANCELLED)
        .values("product_name_snapshot")
        .annotate(
            units_sold=Sum("quantity"),
            revenue=Sum(F("unit_price_fcfa_snapshot") * F("quantity")),
        )
        .order_by("-units_sold")[:10]
    )

    daily_sales = (
        valid_orders.filter(created_at__date__gte=period_start, created_at__date__lte=today)
        .annotate(sale_date=TruncDate("created_at"))
        .values("sale_date")
        .annotate(revenue=Sum("total_fcfa"), orders=Count("pk"))
        .order_by("sale_date")
    )
    daily_sales_by_date = {row["sale_date"]: row for row in daily_sales}
    sales_chart_data = []
    for day_offset in range(30):
        sale_date = period_start + timedelta(days=day_offset)
        day_data = daily_sales_by_date.get(sale_date, {})
        sales_chart_data.append(
            {
                "label": sale_date.strftime("%d/%m"),
                "revenue": int(day_data.get("revenue") or 0),
                "orders": int(day_data.get("orders") or 0),
            }
        )

    product_chart_data = [
        {
            "label": row["product_name_snapshot"],
            "units_sold": int(row["units_sold"] or 0),
        }
        for row in top_products
    ]

    return render(
        request,
        "backoffice/stats.html",
        {
            "active_nav": "stats",
            "page_title": "Statistiques",
            "total_revenue": total_revenue,
            "total_orders": total_orders,
            "top_products": top_products,
            "sales_chart_data": sales_chart_data,
            "product_chart_data": product_chart_data,
            "sales_chart_has_data": any(day["orders"] for day in sales_chart_data),
        },
    )
