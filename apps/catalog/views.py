from django.core.paginator import Paginator
from django.db.models import Count, Min, Q
from django.shortcuts import get_object_or_404, render

from apps.catalog.models import Category, Product


def home(request):
    q = (request.GET.get("q") or "").strip()
    cat_slug = (request.GET.get("cat") or "").strip()
    sort = (request.GET.get("sort") or "").strip()

    categories = (
        Category.objects.filter(is_active=True)
        .annotate(active_products_count=Count("products", filter=Q(products__is_active=True)))
        .order_by("display_order", "name")
    )

    products = (
        Product.objects.filter(is_active=True)
        .select_related("category")
        .prefetch_related("variants")
        .annotate(lowest_price=Min("variants__price_fcfa"))
    )

    if q:
        products = products.filter(
            Q(name__icontains=q)
            | Q(short_description__icontains=q)
            | Q(category__name__icontains=q)
        )

    if cat_slug:
        products = products.filter(category__slug=cat_slug)

    if sort == "asc":
        products = products.order_by("lowest_price", "id")
    elif sort == "desc":
        products = products.order_by("-lowest_price", "id")
    else:
        products = products.order_by("id")

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "categories": categories,
        "products": page_obj.object_list,
        "page_obj": page_obj,
        "q": q,
        "selected_cat": cat_slug,
        "sort": sort,
    }
    return render(request, "store/home.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("variants"),
        slug=slug,
        is_active=True,
    )
    related_products = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)
        .prefetch_related("variants")[:4]
    )
    return render(
        request,
        "store/product_detail.html",
        {"product": product, "related_products": related_products},
    )
