from django import forms
from apps.orders.models import Order
from apps.shipping.models import DeliveryZone


class CheckoutForm(forms.Form):
    PREPAY_METHOD_CHOICES = [
        (Order.PaymentMethod.WAVE, "Wave"),
        (Order.PaymentMethod.ORANGE_MONEY, "Orange Money"),
        (Order.PaymentMethod.MTN_MONEY, "MTN Money"),
        (Order.PaymentMethod.WESTERN_UNION, "Western Union"),
        (Order.PaymentMethod.OTHER_LOCAL, "Autre moyen disponible dans ma localité"),
    ]

    customer_name = forms.CharField(
        label="Nom complet",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Votre nom complet"}),
    )
    customer_phone = forms.CharField(
        label="Téléphone (WhatsApp de préférence)",
        max_length=40,
        widget=forms.TextInput(attrs={"placeholder": "+225 ..."}),
    )
    delivery_zone = forms.ModelChoiceField(
        label="Zone de livraison",
        queryset=DeliveryZone.objects.filter(is_active=True).order_by("display_order", "name"),
        empty_label="Choisir une zone de livraison",
    )
    delivery_address = forms.CharField(
        label="Adresse de livraison",
        widget=forms.Textarea(attrs={"rows": 3, "placeholder": "Quartier, repère, ville / pays..."}),
    )
    payment_method = forms.ChoiceField(
        label="Moyen de paiement (hors Abidjan)",
        choices=PREPAY_METHOD_CHOICES,
        required=False,
        initial=Order.PaymentMethod.WAVE,
    )
    payment_reference = forms.CharField(
        label="Référence de transaction (si déjà payé)",
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Ex. numéro de transaction Wave / OM / MTN"}),
    )
