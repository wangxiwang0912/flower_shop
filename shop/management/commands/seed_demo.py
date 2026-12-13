"""
Демонстрационные данные: python manage.py seed_demo

Создаёт букеты каталога и тестовых пользователей (администратор и клиент).
"""

from django.core.management.base import BaseCommand

from shop.models import Bouquet, User

BOUQUETS = [
    {
        "name": "Весеннее настроение",
        "description": "Нежная композиция из тюльпанов и гиацинтов — символ пробуждения весны.",
        "price": 2890,
        "composition": ["тюльпаны 15 шт", "гиацинты 3 шт", "эвкалипт", "крафт-упаковка"],
        "category": Bouquet.Category.MARCH8,
        "in_stock": True,
    },
    {
        "name": "Розовое облако",
        "description": "Пышный букет из розовых пионов и кустовых роз в мягкой упаковке.",
        "price": 4550,
        "composition": ["пионы 7 шт", "кустовые розы 5 шт", "лимониум", "атласная лента"],
        "category": Bouquet.Category.AUTHOR,
        "in_stock": True,
    },
    {
        "name": "Белая классика",
        "description": "Строгая свадебная композиция из белых роз и орхидей.",
        "price": 6790,
        "composition": ["белые розы 25 шт", "орхидеи 3 ветки", "фаленопсис", "флористическая губка"],
        "category": Bouquet.Category.WEDDING,
        "in_stock": True,
    },
    {
        "name": "Полевой букет",
        "description": "Ромашки, васильки и злаки — лёгкий букет в стиле прованс.",
        "price": 1990,
        "composition": ["ромашки 11 шт", "васильки", "колосья", "лён"],
        "category": Bouquet.Category.NO_REASON,
        "in_stock": True,
    },
    {
        "name": "Красное сердце",
        "description": "Классика для признания в любви: 51 красная роза.",
        "price": 8900,
        "composition": ["красные розы 51 шт", "рускус", "шляпная коробка"],
        "category": Bouquet.Category.BIRTHDAY,
        "in_stock": True,
    },
    {
        "name": "Солнечный день",
        "description": "Яркий букет из подсолнухов и гербер — для хорошего настроения.",
        "price": 3250,
        "composition": ["подсолнухи 5 шт", "герберы 7 шт", "солидаго", "крафт"],
        "category": Bouquet.Category.NO_REASON,
        "in_stock": False,
    },
    {
        "name": "Мартовская нежность",
        "description": "Мимозы, тюльпаны и веточки вербы — традиционный подарок к 8 Марта.",
        "price": 2450,
        "composition": ["тюльпаны 9 шт", "мимоза 3 ветки", "верба", "лента"],
        "category": Bouquet.Category.MARCH8,
        "in_stock": True,
    },
    {
        "name": "Свадебный каскад",
        "description": "Каскадный букет невесты из роз, гортензий и зелени.",
        "price": 7200,
        "composition": ["розы 15 шт", "гортензия", "эвкалипт", "декоративные ветки"],
        "category": Bouquet.Category.WEDDING,
        "in_stock": True,
    },
]


class Command(BaseCommand):
    help = "Заполняет базу демонстрационными букетами и тестовыми пользователями"

    def handle(self, *args, **options):
        created = 0
        for data in BOUQUETS:
            _, is_created = Bouquet.objects.get_or_create(name=data["name"], defaults=data)
            created += int(is_created)
        self.stdout.write(self.style.SUCCESS(f"Букеты: добавлено {created} из {len(BOUQUETS)}"))

        if not User.objects.filter(email="admin@flowershop.ru").exists():
            User.objects.create_superuser(
                email="admin@flowershop.ru",
                password="admin12345",
                full_name="Администратор магазина",
                phone="+7 495 000-00-00",
            )
            self.stdout.write(self.style.SUCCESS("Создан администратор admin@flowershop.ru / admin12345"))

        if not User.objects.filter(email="client@flowershop.ru").exists():
            User.objects.create_user(
                email="client@flowershop.ru",
                password="client12345",
                full_name="Иванова Анна",
                phone="+7 900 111-22-33",
            )
            self.stdout.write(self.style.SUCCESS("Создан клиент client@flowershop.ru / client12345"))

        self.stdout.write(self.style.SUCCESS("Демо-данные готовы"))