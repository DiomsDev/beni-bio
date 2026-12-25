from django import forms
from django.forms import inlineformset_factory

from apps.catalog.models import Category, Product, ProductVariant
from apps.promotions.models import PromoCode
from apps.shipping.models import DeliveryZone, FreeShippingConfig


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "subtitle", "image", "display_order", "is_active"]
        labels = {
            "name": "Nom de la catégorie",
            "subtitle": "Sous-titre",
            "image": "Image (facultatif)",
            "display_order": "Ordre d'affichage",
            "is_active": "Active",
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "category",
            "name",
            "short_description",
            "composition",
            "usage_instructions",
            "is_traditional_medicine",
            "needs_review",
            "image",
            "stock_quantity",
            "low_stock_threshold",
            "is_active",
        ]
        labels = {
            "category": "Catégorie",
            "name": "Nom du produit",
            "short_description": "Description courte",
            "composition": "Composition",
            "usage_instructions": "Mode d'emploi",
            "is_traditional_medicine": "Médicament traditionnel (sans promesse de guérison)",
            "needs_review": "À vérifier",
            "image": "Photo du produit",
            "stock_quantity": "Quantité en stock",
            "low_stock_threshold": "Seuil d'alerte stock faible",
            "is_active": "Actif en boutique",
        }
        widgets = {
            "short_description": forms.Textarea(attrs={"rows": 2}),
            "composition": forms.Textarea(attrs={"rows": 2}),
            "usage_instructions": forms.Textarea(attrs={"rows": 2}),
        }


ProductVariantFormSet = inlineformset_factory(
    Product,
    ProductVariant,
    fields=["label", "price_fcfa", "is_default", "display_order"],
    extra=2,
    can_delete=True,
    labels={
        "label": "Libellé (ex. 35 ml, 1 kg, Lot)",
        "price_fcfa": "Prix (FCFA)",
        "is_default": "Par défaut",
        "display_order": "Ordre",
    },
)


class PromoCodeForm(forms.ModelForm):
    class Meta:
        model = PromoCode
        fields = [
            "code",
            "discount_type",
            "discount_value",
            "min_subtotal_fcfa",
            "valid_from",
            "valid_until",
            "usage_limit",
            "is_active",
        ]
        labels = {
            "code": "Code promo",
            "discount_type": "Type de remise",
            "discount_value": "Valeur (% ou FCFA)",
            "min_subtotal_fcfa": "Sous-total minimum (FCFA)",
            "valid_from": "Valide à partir du",
            "valid_until": "Valide jusqu'au",
            "usage_limit": "Limite d'utilisations",
            "is_active": "Actif",
        }
        widgets = {
            "valid_from": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "valid_until": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class FreeShippingConfigForm(forms.ModelForm):
    class Meta:
        model = FreeShippingConfig
        fields = ["is_enabled", "threshold_fcfa"]
        labels = {
            "is_enabled": "Activer la livraison gratuite",
            "threshold_fcfa": "Seuil de commande (FCFA)",
        }


class DeliveryZoneForm(forms.ModelForm):
    class Meta:
        model = DeliveryZone
        fields = ["name", "fee_fcfa", "payment_rule", "is_international", "is_active"]
        labels = {
            "name": "Nom de la zone",
            "fee_fcfa": "Frais (FCFA, vide si International)",
            "payment_rule": "Règle de paiement",
            "is_international": "International",
            "is_active": "Active",
        }
