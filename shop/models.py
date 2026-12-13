"""
Модели предметной области «Веб-приложение для заказа цветов».

Сущности (см. Задание 1):
    * User      — Пользователь (Клиент), реализован через AbstractUser;
    * Bouquet   — Букет (Товар);
    * Order     — Заказ;
    * OrderItem — промежуточная таблица связи «Заказ (M) — Букет (M)».
"""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.urls import reverse


class UserManager(BaseUserManager):
    """Менеджер пользователей: вход по email вместо username."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Электронная почта обязательна")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(email, password, **extra_fields)


class User(AbstractUser):
    """Сущность 3. Пользователь (Клиент) — опциональная авторизация."""

    username = None
    email = models.EmailField("Электронная почта", unique=True)
    full_name = models.CharField("ФИО", max_length=150, blank=True)
    phone = models.CharField("Телефон", max_length=20, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.full_name or self.email


class Bouquet(models.Model):
    """Сущность 1. Букет (Товар)."""

    class Category(models.TextChoices):
        WEDDING = "Свадебные", "Свадебные"
        MARCH8 = "8 Марта", "8 Марта"
        BIRTHDAY = "День рождения", "День рождения"
        NO_REASON = "Без повода", "Без повода"
        AUTHOR = "Авторские", "Авторские"

    name = models.CharField("Название букета", max_length=120)
    description = models.TextField("Описание композиции", blank=True)
    # Денежные суммы храним в Decimal, а не в float, чтобы избежать
    # ошибок округления при подсчёте итоговой стоимости.
    price = models.DecimalField("Стоимость, руб.", max_digits=10, decimal_places=2)
    composition = models.JSONField("Состав букета", default=list, blank=True)
    image_url = models.URLField("Ссылка на фотографию", blank=True)
    in_stock = models.BooleanField("В наличии", default=True)
    category = models.CharField(
        "Категория", max_length=40, choices=Category.choices, default=Category.NO_REASON
    )
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)

    class Meta:
        verbose_name = "Букет"
        verbose_name_plural = "Букеты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("shop:bouquet_detail", args=[self.pk])

    @property
    def composition_text(self):
        """Состав в виде строки, например: «розы 15 шт, эвкалипт, упаковка»."""
        if isinstance(self.composition, (list, tuple)):
            return ", ".join(str(item) for item in self.composition)
        return str(self.composition or "")


class Order(models.Model):
    """Сущность 2. Заказ."""

    class Status(models.TextChoices):
        NEW = "Новый", "Новый"
        PROCESSING = "В обработке", "В обработке"
        DELIVERED = "Доставлен", "Доставлен"
        CANCELLED = "Отменён", "Отменён"

    user = models.ForeignKey(
        User,
        verbose_name="Клиент",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        help_text="Заполняется, если заказ оформлен авторизованным пользователем",
    )
    customer_name = models.CharField("Имя и фамилия клиента", max_length=150)
    phone = models.CharField("Контактный телефон", max_length=20)
    delivery_address = models.CharField("Адрес доставки", max_length=255)
    total_price = models.DecimalField(
        "Итоговая сумма, руб.", max_digits=10, decimal_places=2, default=0
    )
    status = models.CharField(
        "Статус заказа", max_length=20, choices=Status.choices, default=Status.NEW
    )
    delivery_date = models.DateTimeField("Желаемая дата и время доставки")
    created_at = models.DateTimeField("Дата оформления", auto_now_add=True)
    comment = models.TextField("Комментарий к заказу", blank=True)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Заказ №{self.pk} — {self.customer_name}"

    def get_absolute_url(self):
        return reverse("shop:order_detail", args=[self.pk])

    def recalculate_total(self):
        """Пересчитывает итоговую сумму по позициям и сохраняет её."""
        total = sum((item.subtotal for item in self.items.all()), start=0)
        self.total_price = total
        self.save(update_fields=["total_price"])
        return total


class OrderItem(models.Model):
    """Промежуточная таблица Заказ (M) — Букет (M)."""

    order = models.ForeignKey(
        Order, verbose_name="Заказ", on_delete=models.CASCADE, related_name="items"
    )
    bouquet = models.ForeignKey(
        Bouquet, verbose_name="Букет", on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.PositiveIntegerField("Количество", default=1)
    # Цена фиксируется на момент оформления, чтобы изменение прайса
    # не искажало историю уже оформленных заказов.
    unit_price = models.DecimalField("Цена за штуку, руб.", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
        constraints = [
            models.UniqueConstraint(
                fields=["order", "bouquet"], name="unique_bouquet_in_order"
            )
        ]

    def __str__(self):
        return f"{self.bouquet.name} × {self.quantity}"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity