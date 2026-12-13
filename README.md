# Цветочная лавка — веб-приложение для заказа цветов

Учебный проект по дисциплине «Веб-программирование» (Задание 2): Django-проект
для онлайн-заказа цветов. Реализованы модели предметной области (Задание 1),
маршрутизация всех страниц сайта и рабочие прототипы представлений.

## Стек

- Python 3.12+, Django 5.2
- SQLite (встроенная база данных, не требует установки)
- HTML + CSS (шаблоны Django, собственный файл стилей без внешних CDN)

## Быстрый старт

```bash
# 1. Клонировать репозиторий и перейти в каталог проекта
git clone <адрес-репозитория>
cd flower_shop

# 2. Создать и активировать виртуальное окружение
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux / macOS:
source .venv/bin/activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Применить миграции
python manage.py migrate

# 5. Заполнить каталог демонстрационными данными (необязательно)
python manage.py seed_demo

# 6. Запустить сервер разработки
python manage.py runserver
```

Сайт: <http://127.0.0.1:8000/> · Админ-панель: <http://127.0.0.1:8000/admin/>

### Тестовые аккаунты (после `seed_demo`)

| Роль | Email | Пароль |
|---|---|---|
| Администратор | admin@flowershop.ru | admin12345 |
| Клиент | client@flowershop.ru | client12345 |

Суперпользователя можно создать и вручную: `python manage.py createsuperuser`
(логин — email).

## Список страниц

Полный перечень страниц с адресами, именами маршрутов, представлениями
и описанием — в файле **[PAGES.md](PAGES.md)**. Кратко:

| Страница | URL |
|---|---|
| Главная | `/` |
| Каталог | `/catalog/` |
| Карточка букета | `/bouquet/<id>/` |
| Корзина | `/cart/` |
| Оформление заказа | `/checkout/` |
| Подтверждение заказа | `/order/<id>/success/` |
| Мои заказы | `/orders/` |
| Детали заказа | `/orders/<id>/` |
| Вход / Регистрация / Выход | `/login/`, `/register/`, `/logout/` |
| Личный кабинет | `/profile/` |
| О нас / Контакты | `/about/`, `/contacts/` |
| Админ-панель | `/admin/` |

## Структура проекта

```
flower_shop/
├── config/                 # настройки проекта
│   ├── settings.py         # БД, шаблоны, локализация, статика, AUTH_USER_MODEL
│   └── urls.py             # подключение admin и маршрутов shop
├── shop/                   # основное приложение
│   ├── models.py           # User, Bouquet, Order, OrderItem
│   ├── views.py            # прототипы представлений всех страниц
│   ├── urls.py             # маршруты страниц (app_name = "shop")
│   ├── forms.py            # RegisterForm, CheckoutForm
│   ├── cart.py             # корзина в сессии
│   ├── admin.py            # настройка админ-панели
│   ├── context_processors.py  # счётчик товаров в шапке
│   ├── management/commands/seed_demo.py  # демо-данные
│   └── templates/shop/     # шаблоны страниц
├── templates/              # base.html, 404.html, 500.html
├── static/css/style.css    # оформление сайта
├── PAGES.md                # список страниц с адресами и описанием
└── requirements.txt
```

## Модель данных

| Модель | Назначение | Ключевые поля |
|---|---|---|
| `User` | клиент / администратор | email (логин), password (хэш), full_name, phone |
| `Bouquet` | букет в каталоге | name, description, price, composition (JSON-список), image_url, in_stock, category |
| `Order` | заказ | user, customer_name, phone, delivery_address, total_price, status, delivery_date, created_at |
| `OrderItem` | позиция заказа (M:N) | order, bouquet, quantity, unit_price |

Связи: `User 1 — M Order` (внешний ключ `user`), `Order M — M Bouquet`
через промежуточную модель `OrderItem`.

## Реализованная логика

- Каталог с поиском (`?q=`), фильтром по категории и сортировкой по цене.
- Корзина в сессии: добавление, изменение количества, удаление.
- Оформление заказа в транзакции: создание `Order` + `OrderItem`,
  автоматический расчёт `total_price`, очистка корзины.
- Регистрация и вход по email, личный кабинет, история и статусы заказов.
- Админ-панель для управления букетами и заказами.

## Что планируется на следующих этапах

- Приём онлайн-оплаты и интеграция с платёжным шлюзом.
- Уведомления клиенту и флористу (email/SMS), статусы доставки в реальном времени.
- Загрузка собственных фотографий букетов (`ImageField` + MEDIA).
- Тесты представлений и моделей (`shop/tests.py`).
- Настройки production: `DEBUG=False`, PostgreSQL, `collectstatic`, gunicorn.

## Примечания

- Денежные суммы хранятся в `DecimalField`, а не в `float`, чтобы избежать
  ошибок округления при расчёте итоговой стоимости.
- `db.sqlite3` не хранится в репозитории (см. `.gitignore`) — база создаётся
  командами `migrate` и `seed_demo`.