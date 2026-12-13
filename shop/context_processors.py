"""Контекстный процессор: количество товаров в корзине для шапки сайта."""

from .cart import Cart


def cart_summary(request):
    cart = Cart(request)
    return {"cart_items_count": len(cart)}