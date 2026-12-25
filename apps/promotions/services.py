from apps.promotions.models import PromoCode


def evaluate_promo_code(
    code: str | None, subtotal_fcfa: int
) -> tuple[PromoCode | None, int, str]:
    """
    Retourne (promo_obj_ou_None, remise_fcfa, message).
    """
    if not code or not code.strip():
        return None, 0, ""

    normalized = code.strip().upper()
    try:
        promo = PromoCode.objects.get(code=normalized)
    except PromoCode.DoesNotExist:
        return None, 0, "Code promo invalide."

    is_valid, reason = promo.is_valid_for_subtotal(subtotal_fcfa)
    if not is_valid:
        return None, 0, reason

    discount = promo.compute_discount(subtotal_fcfa)
    return promo, discount, f"Code {promo.code} appliqué."
