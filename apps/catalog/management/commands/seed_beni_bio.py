from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.catalog.models import Category, Product, ProductVariant
from apps.promotions.models import PromoCode
from apps.shipping.models import DeliveryZone, FreeShippingConfig

CATEGORIES_DATA = [
    ("Huiles essentielles", "Flacons de 35 ml", 1),
    ("Savons bio", "Savons artisanaux", 2),
    ("Poudres et huiles", "Poudres et leurs huiles", 3),
    ("Huiles bio et beurres", "Coco, palmiste, karité, cacao", 4),
    ("Ventre plat", "Thé, huile, crème, gommage", 5),
    ("Anti-vergetures", "Lotion, savon, huile, crème", 6),
    ("Rondeurs", "Soins fessier, seins, bassins", 7),
    ("Corps", "Hydratation & douceur", 8),
    ("Visage", "Rituels de soin", 9),
    ("Capillaire", "Gamme Pousse Plus", 10),
    ("Médicaments traditionnels", "Description à valider", 11),
]

PRODUCTS_DATA = [
    ("Huile de Citron", "Huiles essentielles", "Flacon de 35 ml.", [("35 ml", 500)], False),
    ("Huile de Carotte", "Huiles essentielles", "Flacon de 35 ml.", [("35 ml", 500)], False),
    ("Huile d'Olive", "Huiles essentielles", "Flacon de 35 ml.", [("35 ml", 500)], False),
    ("Huile de Concombre", "Huiles essentielles", "Flacon de 35 ml.", [("35 ml", 500)], False),
    ("Huile de Persil", "Huiles essentielles", "Flacon de 35 ml.", [("35 ml", 500)], False),
    ("Savon Carotte", "Savons bio", "Savon artisanal à la carotte.", [("1 savon", 300), ("2 savons", 500)], False),
    ("Savon au Persil", "Savons bio", "Savon artisanal au persil.", [("1 savon", 300), ("2 savons", 500)], False),
    ("Savon Concombre", "Savons bio", "Savon artisanal au concombre.", [("1 savon", 300), ("2 savons", 500)], False),
    ("Savon Cacao & Clou de Girofle", "Savons bio", "Savon artisanal cacao et clou de girofle.", [("1 savon", 300), ("2 savons", 500)], False),
    ("Savon Noir Brut", "Savons bio", "À base de noix de palme, de miel et d'aloe vera.", [("1 boule", 200), ("3 boules", 500)], False),
    ("Curcuma", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Moringa", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Petit Cola", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Maca", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Chebe", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Kigelia", "Poudres et huiles", "Poudre ou huile.", [("Poudre 100 g", 500), ("Huile 35 ml", 500)], False),
    ("Apki", "Poudres et huiles", "Poudre 100 % bio en boîte, ou huile.", [("Poudre (boîte)", 500), ("Huile 35 ml", 500)], False),
    ("Caca d'Éléphant", "Poudres et huiles", "Poudre 100 % bio en boîte, ou huile.", [("Poudre (boîte)", 500), ("Huile 35 ml", 500)], False),
    ("Huile de Noix Palmiste", "Huiles bio et beurres", "Pressée à froid (claire) ou à chaud (noire). Vente en gros et au détail.", [("Claire (à froid) – 1 L", 3000), ("Noire (à chaud) – 1 L", 3000)], False),
    ("Huile de Coco Pressée à Froid", "Huiles bio et beurres", "Pressée à froid.", [("35 ml", 500), ("½ litre", 2000), ("1 litre", 4000)], False),
    ("Beurre de Karité Qualité BIO", "Huiles bio et beurres", "Beurre de karité de qualité bio.", [("Pot", 500), ("1 kg", 2500)], False),
    ("Beurre de Cacao Brut BIO", "Huiles bio et beurres", "Beurre de cacao brut bio.", [("Pot", 1000), ("1 kg", 5000)], False),
    ("Thé Ventre Plat", "Ventre plat", "Thé de la gamme ventre plat.", [("Sachet", 2500)], False),
    ("Huile Ventre Plat", "Ventre plat", "Huile de la gamme ventre plat.", [("Flacon", 2000)], False),
    ("Crème Chauffante Ventre Plat", "Ventre plat", "Crème chauffante.", [("Pot", 2000)], False),
    ("Gommage Chauffant Ventre Plat", "Ventre plat", "Gommage chauffant.", [("Flacon", 1000)], False),
    ("Lotion Anti-Vergetures", "Anti-vergetures", "Lotion anti-vergetures.", [("Flacon", 1000)], False),
    ("Savon Anti-Vergetures", "Anti-vergetures", "Savon anti-vergetures.", [("Savon", 500)], False),
    ("Huile Anti-Vergetures", "Anti-vergetures", "Huile anti-vergetures.", [("Flacon", 2000)], False),
    ("Crème Anti-Vergetures", "Anti-vergetures", "Crème anti-vergetures.", [("Pot", 2000)], False),
    ("Gommage Fessier et Seins", "Rondeurs", "Gommage pour fessier et seins.", [("Flacon", 1000)], False),
    ("Crème de Massage 3 en 1", "Rondeurs", "Fesses, seins et troisième pied.", [("Pot", 2000)], False),
    ("Huile de Massage 3 en 1", "Rondeurs", "Fesses, seins et troisième pied.", [("Flacon", 2000)], False),
    ("Caolin Fessier, Seins, Bassins", "Rondeurs", "Fessier, seins, bassins et mollets.", [("Pot", 1500)], False),
    ("Suppo Fessier et Bassins", "Rondeurs", "À base de caca d'éléphant. Boîte de 30.", [("Boîte de 30", 3000)], False),
    ("Poudre à Purger", "Rondeurs", "Fesses, bassins, ballonnement.", [("Pot", 2000)], False),
    ("Sirop Belle Forme", "Rondeurs", "Sirop de la gamme rondeurs.", [("Flacon", 2000)], False),
    ("Céréale Rondeurs", "Rondeurs", "Maca, aguaje, fenugrec.", [("La boîte", 2500)], False),
    ("Toofis Prise de Poids Rondeurs", "Rondeurs", "Maca, aguaje, fenugrec. Boîte de 20 + huile de massage en bonus.", [("Boîte de 20", 4000)], False),
    ("Gommage Noix de Palme", "Corps", "Gommage à la noix de palme moulue.", [("Petit pot", 1500), ("Grand pot", 3000)], False),
    ("Savon Pomme de Terre & Cacao", "Corps", "Savon à base de pommes de terre et cacao.", [("Petit format", 1500), ("Grand format", 4000)], True),
    ("Savon à base de Riz", "Corps", "Savon au riz.", [("Savon", 1500)], False),
    ("Gel Douche Cacao & Miel", "Corps", "Gel douche à base de cacao et de miel.", [("Flacon", 3000)], False),
    ("Crème Chantilly Corps Curcuma", "Corps", "Crème chantilly à base de curcuma.", [("Pot", 2000)], False),
    ("Lait Corps Super Hydratant", "Corps", "Lait pour le corps, hydratation intense.", [("Flacon", 2000)], False),
    ("Huile Réparatrice Corps", "Corps", "Flacon de 60 ml.", [("60 ml", 2000)], False),
    ("Crème Gommante Visage", "Visage", "Exfolie en douceur.", [("Pot", 1500)], False),
    ("Savon Visage Pomme de Terre + Concombre", "Visage", "Savon visage pomme de terre et concombre.", [("Flacon", 1000)], False),
    ("Huile Réparatrice Visage", "Visage", "Huile pour le visage.", [("Flacon", 2000)], False),
    ("Lotion Visage", "Visage", "Lotion pour le visage.", [("Flacon", 2000)], False),
    ("Masque Visage Pomme de Terre + Concombre", "Visage", "Masque visage pomme de terre et concombre.", [("Pot", 2000)], False),
    ("Crème Chantilly Hydratante Visage", "Visage", "Crème hydratante pour le visage.", [("Pot", 2000)], False),
    ("Kit Visage", "Visage", "Kit visage dégraissant : crème gommante + savon visage.", [("Kit", 2000)], True),
    ("Huile Capillaire Pousse Plus", "Capillaire", "Huile capillaire de la gamme Pousse Plus.", [("Flacon", 2000)], False),
    ("Lotion Capillaire 3 en 1", "Capillaire", "Lotion capillaire.", [("Flacon", 1500)], False),
    ("Crème Capillaire Adoucissante", "Capillaire", "Crème capillaire adoucissante.", [("Pot", 2000)], False),
    ("Masque Capillaire", "Capillaire", "Masque capillaire.", [("Pot", 2000)], False),
    ("Shampooing Solide", "Capillaire", "Shampooing solide, 2 tranches.", [("2 tranches", 1500)], False),
    ("Shampooing Liquide 2 en 1", "Capillaire", "Shampooing liquide 2 en 1.", [("Flacon", 2000)], False),
    ("Mini Kit Capillaire Pousse Plus", "Capillaire", "Huile + lotion.", [("Mini kit", 3000)], False),
    ("Gamme Capillaire Pousse Plus", "Capillaire", "Masque + shampooing liquide + crème + lotion + huile.", [("Gamme complète", 8000)], False),
    ("Gonbgé Vert", "Médicaments traditionnels", "Paquet de 15 infusettes.", [("Paquet de 15", 3500)], False),
    ("Gonbgé Rouge", "Médicaments traditionnels", "Paquet de 15 infusettes.", [("Paquet de 15", 4000)], False),
    ("Arrêt Cigarette / Alcool", "Médicaments traditionnels", "Paquet de 15.", [("Paquet de 15", 4000)], False),
    ("Secret de Femme", "Médicaments traditionnels", "Poudre + kodjo – bain vapeur.", [("Lot", 2000)], False),
    ("Caolin Traditionnel", "Médicaments traditionnels", "Kaolin traditionnel.", [("Pièce", 1500)], False),
]

ZONES_DATA = [
    ("attecoube", "Abidjan – Attécoubé", 1000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 1),
    ("adjame", "Abidjan – Adjamé", 1000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 2),
    ("bingerville", "Abidjan – Bingerville", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 3),
    ("anyama", "Abidjan – Anyama", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 4),
    ("yop17", "Abidjan – Yopougon km17", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 5),
    ("yop22", "Abidjan – Yopougon km22", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 6),
    ("gonzague", "Abidjan – Gonzagueville", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 7),
    ("vridi", "Abidjan – Vridi", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 8),
    ("anani", "Abidjan – Anani", 2000, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 9),
    ("autre", "Abidjan – autre commune", 1500, DeliveryZone.PaymentRule.PAY_ON_DELIVERY, False, 10),
    ("ci", "Hors Abidjan (Côte d'Ivoire)", 2000, DeliveryZone.PaymentRule.PAY_BEFORE_SHIPPING, False, 11),
    ("intl", "International", None, DeliveryZone.PaymentRule.PAY_BEFORE_SHIPPING, True, 12),
]


class Command(BaseCommand):
    help = "Peuple la base avec les 11 catégories, 66 produits BENI BIO, zones de livraison et configuration par défaut."

    def handle(self, *args, **options):
        cat_map = {}
        for name, subtitle, order in CATEGORIES_DATA:
            cat, _ = Category.objects.update_or_create(
                name=name,
                defaults={
                    "slug": slugify(name),
                    "subtitle": subtitle,
                    "display_order": order,
                    "is_active": True,
                },
            )
            cat_map[name] = cat

        for idx, (name, cat_name, desc, variants, needs_review) in enumerate(PRODUCTS_DATA):
            product, _ = Product.objects.update_or_create(
                name=name,
                defaults={
                    "category": cat_map[cat_name],
                    "short_description": desc,
                    "is_traditional_medicine": (cat_name == "Médicaments traditionnels"),
                    "needs_review": needs_review,
                    "stock_quantity": 3 if idx in {2, 19, 30, 44} else 10 + (idx % 7) * 2,
                    "low_stock_threshold": 5,
                    "is_active": True,
                },
            )
            product.variants.all().delete()
            for v_idx, (label, price) in enumerate(variants):
                ProductVariant.objects.create(
                    product=product,
                    label=label,
                    price_fcfa=price,
                    is_default=(v_idx == 0),
                    display_order=v_idx + 1,
                )

        for code, z_name, fee, rule, is_intl, z_order in ZONES_DATA:
            DeliveryZone.objects.update_or_create(
                code=code,
                defaults={
                    "name": z_name,
                    "fee_fcfa": fee,
                    "payment_rule": rule,
                    "is_international": is_intl,
                    "display_order": z_order,
                    "is_active": True,
                },
            )

        FreeShippingConfig.objects.get_or_create(
            pk=1, defaults={"is_enabled": False, "threshold_fcfa": None}
        )

        PromoCode.objects.get_or_create(
            code="BIENVENUE",
            defaults={
                "discount_type": PromoCode.DiscountType.PERCENT,
                "discount_value": 10,
                "is_active": True,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed terminé : {len(cat_map)} catégories, {len(PRODUCTS_DATA)} produits, {len(ZONES_DATA)} zones."
            )
        )
