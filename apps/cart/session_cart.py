from apps.catalog.models import ProductVariant

CART_SESSION_KEY = "beni_bio_cart"
PROMO_SESSION_KEY = "beni_bio_promo_code"


class SessionCart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if not isinstance(cart, dict):
            cart = {}
            self.session[CART_SESSION_KEY] = cart
        self.cart = cart

    def _save(self):
        self.session[CART_SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, variant_id: int, quantity: int = 1):
        if quantity < 1:
            return
        key = str(variant_id)
        current = int(self.cart.get(key, 0))
        self.cart[key] = current + int(quantity)
        self._save()

    def set_quantity(self, variant_id: int, quantity: int):
        key = str(variant_id)
        if quantity <= 0:
            self.cart.pop(key, None)
        else:
            self.cart[key] = int(quantity)
        self._save()

    def remove(self, variant_id: int):
        key = str(variant_id)
        if key in self.cart:
            del self.cart[key]
            self._save()

    def clear(self):
        self.session.pop(CART_SESSION_KEY, None)
        self.session.pop(PROMO_SESSION_KEY, None)
        self.session.modified = True

    def set_promo_code(self, code: str | None):
        if code:
            self.session[PROMO_SESSION_KEY] = code.strip().upper()
        else:
            self.session.pop(PROMO_SESSION_KEY, None)
        self.session.modified = True

    def get_promo_code(self) -> str | None:
        return self.session.get(PROMO_SESSION_KEY)

    def get_items(self) -> list[dict]:
        variant_ids = [int(k) for k in self.cart.keys() if int(self.cart[k]) > 0]
        if not variant_ids:
            return []
        variants = ProductVariant.objects.select_related("product", "product__category").filter(
            pk__in=variant_ids, product__is_active=True
        )
        by_id = {v.pk: v for v in variants}
        items = []
        for vid_str, qty in self.cart.items():
            vid = int(vid_str)
            variant = by_id.get(vid)
            if not variant:
                continue
            q = int(qty)
            line_total = variant.price_fcfa * q
            items.append(
                {
                    "variant": variant,
                    "product": variant.product,
                    "quantity": q,
                    "unit_price_fcfa": variant.price_fcfa,
                    "line_total_fcfa": line_total,
                }
            )
        return items

    def get_subtotal_fcfa(self) -> int:
        return sum(item["line_total_fcfa"] for item in self.get_items())

    def total_items_count(self) -> int:
        return sum(int(q) for q in self.cart.values() if int(q) > 0)
