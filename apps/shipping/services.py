from apps.shipping.models import DeliveryZone, FreeShippingConfig


def compute_shipping_fee(
    zone: DeliveryZone, discounted_subtotal_fcfa: int
) -> tuple[int | None, bool]:
    """
    Retourne (frais_fcfa, livraison_gratuite_appliquee).
    Pour l'international, les frais sont calculés manuellement après commande (None).
    """
    if zone.is_international:
        return None, False

    free_cfg = FreeShippingConfig.get_solo()
    if free_cfg.is_applicable(discounted_subtotal_fcfa):
        return 0, True

    return zone.fee_fcfa or 0, False
