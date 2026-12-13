"""Корзина покупателя на основе сессии (без хранения в БД)."""

from decimal import Decimal

from .models import Bouquet

CART_SESSION_KEY = "cart"


class Cart:
    """
    Корзина хранится в сессии в виде {"<id букета>": {"quantity": N, "price": "1234.00"}}.
    Итоговая стоимость считается автоматически при каждом обращении.
    """

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_KEY)
        if cart is None:
            cart = self.session[CART_SESSION_KEY] = {}
        self.cart = cart

    # --- изменение содержимого ---
    def add(self, bouquet, quantity=1, override=False):
        bouquet_id = str(bouquet.pk)
        if bouquet_id not in self.cart:
            self.cart[bouquet_id] = {"quantity": 0, "price": str(bouquet.price)}
        if override:
            self.cart[bouquet_id]["quantity"] = max(1, int(quantity))
        else:
            self.cart[bouquet_id]["quantity"] += int(quantity)
        self.save()

    def update(self, bouquet_id, quantity):
        bouquet_id = str(bouquet_id)
        quantity = int(quantity)
        if bouquet_id in self.cart:
            if quantity > 0:
                self.cart[bouquet_id]["quantity"] = quantity
            else:
                self.remove(bouquet_id)

    def remove(self, bouquet_id):
        bouquet_id = str(bouquet_id)
        if bouquet_id in self.cart:
            del self.cart[bouquet_id]
            self.save()

    def clear(self):
        self.session[CART_SESSION_KEY] = {}
        self.session.modified = True

    def save(self):
        self.session.modified = True

    # --- чтение ---
    def __len__(self):
        """Общее количество букетов в корзине."""
        return sum(item["quantity"] for item in self.cart.values())

    def __iter__(self):
        """Позиции корзины с подтянутыми объектами Bouquet из БД."""
        bouquets = Bouquet.objects.filter(pk__in=self.cart.keys())
        cart = {str(b.pk): b for b in bouquets}
        for bouquet_id, item in self.cart.items():
            bouquet = cart.get(str(bouquet_id))
            if bouquet is None:  # товар удалён из каталога
                continue
            price = Decimal(item["price"])
            yield {
                "bouquet": bouquet,
                "quantity": item["quantity"],
                "price": price,
                "subtotal": price * item["quantity"],
            }

    def get_total_price(self):
        return sum((item["subtotal"] for item in self), start=Decimal("0.00"))