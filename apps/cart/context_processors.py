from django.conf import settings
from apps.cart.session_cart import SessionCart


def shop_and_cart(request):
    cart = SessionCart(request)
    return {
        "SHOP_NAME": getattr(settings, "SHOP_NAME", "BENI BIO"),
        "SHOP_TAGLINE": getattr(settings, "SHOP_TAGLINE", "100 % naturels • bio • artisanaux"),
        "SHOP_ADDRESS": getattr(settings, "SHOP_ADDRESS", "Attécoubé, marché face Commissariat 10e, Abidjan"),
        "SHOP_WHATSAPP_DISPLAY": getattr(settings, "SHOP_WHATSAPP_DISPLAY", "+225 05 86 41 66 23"),
        "SHOP_WHATSAPP_NUMBER": getattr(settings, "SHOP_WHATSAPP_NUMBER", "2250586416623"),
        "SHOP_WHATSAPP_URL": getattr(settings, "SHOP_WHATSAPP_URL", "https://wa.me/2250586416623"),
        "SHOP_INSTAGRAM_URL": getattr(settings, "SHOP_INSTAGRAM_URL", "https://www.instagram.com/o_naturel_225/"),
        "SHOP_TIKTOK_URL": getattr(settings, "SHOP_TIKTOK_URL", "https://vt.tiktok.com/ZSpCyBsd2/"),
        "SHOP_FACEBOOK_URL": getattr(settings, "SHOP_FACEBOOK_URL", "https://www.facebook.com/share/1Q1fBw7FZk/"),
        "cart_count": cart.total_items_count(),
    }
