"""Сборка отчёта по заданиям 1–2 в формате .docx (python-docx)."""

import pathlib

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = pathlib.Path(__file__).resolve().parent
SHOTS = ROOT / "docs" / "screens"
IMG = ROOT / "docs" / "img"

PINK = RGBColor(0xB4, 0x52, 0x6C)
DARK = RGBColor(0x2F, 0x2A, 0x2C)

doc = Document()

# ---------------------------------------------------------------- стили ----
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal.font.color.rgb = DARK
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 14)):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = DARK
    st.paragraph_format.first_line_indent = Cm(0)
    st.paragraph_format.space_before = Pt(16 if name == "Heading 1" else 12)
    st.paragraph_format.space_after = Pt(8)
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.keep_with_next = True

section = doc.sections[0]
section.page_height = Cm(29.7)
section.page_width = Cm(21)
section.left_margin = Cm(3)
section.right_margin = Cm(1.5)
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)

CONTENT_WIDTH = Cm(21 - 3 - 1.5)


# -------------------------------------------------------------- хелперы ----
def p(text="", *, bold=False, size=14, align=None, indent=1.25, space_after=0,
      italic=False, font="Times New Roman", color=None):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(indent)
    par.paragraph_format.space_after = Pt(space_after)
    if align is not None:
        par.alignment = align
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font
    run.font.color.rgb = color or DARK
    return par


def bullets(items, *, size=14):
    for item in items:
        par = doc.add_paragraph(style="List Bullet")
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.5
        par.paragraph_format.space_after = Pt(2)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = par.add_run(item)
        run.font.size = Pt(size)
        run.font.name = "Times New Roman"


def code(block):
    for line in block.strip("\n").split("\n"):
        par = doc.add_paragraph()
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.left_indent = Cm(0.4)
        run = par.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "F7F2F4")
        par._p.get_or_add_pPr().append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def caption(text):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.space_after = Pt(12)
    par.paragraph_format.line_spacing = 1.15
    run = par.add_run(text)
    run.font.size = Pt(12)
    run.font.name = "Times New Roman"
    run.italic = True


def picture(path, width_cm=15.5):
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(10)
    par.paragraph_format.space_after = Pt(0)
    par.add_run().add_picture(str(path), width=Cm(width_cm))


def shade(cell, color):
    cell._tc.get_or_add_tcPr().append(parse_shd(color))


def parse_shd(color):
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:color"), "auto")
    el.set(qn("w:fill"), color)
    return el


def table(headers, rows, widths, *, size=11, header_fill="FBE7EC"):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # фиксированная разметка таблицы, иначе Word/LibreOffice пересчитывает ширины
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    for i, w in enumerate(widths):
        t.columns[i].width = Cm(w)
    for i, (h, w) in enumerate(zip(headers, widths)):
        cell = t.rows[0].cells[i]
        cell.width = Cm(w)
        cell.text = ""
        par = cell.paragraphs[0]
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        run = par.add_run(h)
        run.bold = True
        run.font.size = Pt(size)
        run.font.name = "Times New Roman"
        shade(cell, header_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, (value, w) in enumerate(zip(row, widths)):
            cells[i].width = Cm(w)
            cells[i].text = ""
            par = cells[i].paragraphs[0]
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            par.paragraph_format.first_line_indent = Cm(0)
            par.paragraph_format.line_spacing = 1.0
            par.paragraph_format.space_after = Pt(0)
            run = par.add_run(str(value))
            run.font.size = Pt(size)
            run.font.name = "Times New Roman"
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return t


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------------------------------------------------- титульный лист -
p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=10)
p("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
p("Российской Федерации", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("Кафедра информационных технологий", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
for _ in range(4):
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("ОТЧЁТ", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("по заданиям 1–2", size=15, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("Разработка веб-приложения для заказа цветов",
  bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("Дисциплина: «Веб-программирование»",
  size=13, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
for _ in range(4):
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("Выполнил(а): ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
p("Группа: ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
p("Проверил(а): ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
for _ in range(2):
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
p("2026 г.", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
page_break()

# ---------------------------------------------------------------- содержание
doc.add_heading("Содержание", level=1)
for line in [
    "1 Предметная область",
    "2 Модель данных",
    "3 Архитектура Django-проекта",
    "4 Список страниц приложения",
    "5 Маршрутизация и представления",
    "6 Реализованная функциональность",
    "7 Результаты работы приложения",
    "8 Запуск проекта и репозиторий",
    "Заключение",
    "Приложение А. Фрагмент файла models.py",
]:
    p(line, indent=0, space_after=4)
page_break()

# ------------------------------------------------------- 1 предметная область
doc.add_heading("1 Предметная область", level=1)
p("Название: веб-приложение для заказа цветов.")
p("Разрабатываемое веб-приложение представляет собой онлайн-платформу для заказа "
  "цветов. Пользователи могут просматривать каталог доступных букетов, выбирать "
  "подходящие композиции, добавлять их в корзину и оформлять заказы с указанием "
  "адреса и времени доставки. Система автоматически рассчитывает итоговую стоимость "
  "и сохраняет информацию о заказе для дальнейшей обработки.")

doc.add_heading("1.1 Назначение и основные возможности", level=2)
p("Приложение решает три задачи цветочного салона: показать ассортимент, принять "
  "заказ и передать его флористу. Исходя из этого сформулированы основные "
  "функциональные возможности:")
bullets([
    "просмотр каталога букетов с фотографией, описанием, составом, ценой и наличием;",
    "поиск по названию и составу, фильтрация по категории, сортировка по цене;",
    "добавление букетов в корзину с изменением количества и удалением позиций;",
    "оформление заказа: имя и фамилия клиента, телефон, адрес и желаемое время доставки;",
    "автоматический расчёт итоговой стоимости заказа;",
    "регистрация и авторизация клиента, история и отслеживание статусов заказов;",
    "управление каталогом и заказами через административную панель.",
])
p("Статус заказа проходит четыре состояния: «Новый», «В обработке», «Доставлен», "
  "«Отменён». При оформлении заказ получает статус «Новый» и далее изменяется "
  "сотрудником салона в административной панели.")

# ------------------------------------------------------------ 2 модель данных
doc.add_heading("2 Модель данных", level=1)
p("Модель данных включает четыре сущности: букет, заказ, позиция заказа и "
  "пользователь (клиент). Сущность «Позиция заказа» реализует связь «многие ко "
  "многим» между заказами и букетами.")

doc.add_heading("2.1 Сущность «Букет (Товар)»", level=2)
p("Представляет собой цветочную композицию, доступную для заказа в каталоге.")
table(
    ["Поле", "Тип данных", "Описание"],
    [
        ["id", "int", "Уникальный идентификатор букета"],
        ["name", "str", "Название букета (например, «Весеннее настроение»)"],
        ["description", "str", "Текстовое описание композиции"],
        ["price", "decimal", "Стоимость букета в рублях"],
        ["composition", "list", "Состав букета (перечень цветов и декора)"],
        ["image_url", "str", "Ссылка на фотографию букета"],
        ["in_stock", "bool", "Наличие товара на складе (True/False)"],
        ["category", "str", "Категория товара («Свадебные», «8 Марта» и др.)"],
    ],
    widths=[3.6, 3.0, 9.9],
)
p("Поле composition хранится в базе данных как JSON-список строк, что позволяет "
  "выводить состав в виде перечисления и одновременно искать по нему в каталоге. "
  "Для денежных сумм используется тип Decimal вместо float: это исключает ошибки "
  "округления при подсчёте итоговой стоимости.", space_after=6)

doc.add_heading("2.2 Сущность «Заказ»", level=2)
p("Содержит информацию о заказе, оформленном клиентом.")
table(
    ["Поле", "Тип данных", "Описание"],
    [
        ["id", "int", "Уникальный номер заказа"],
        ["user_id", "int (FK)", "Ссылка на пользователя, оформившего заказ"],
        ["customer_name", "str", "Имя и фамилия клиента"],
        ["phone", "str", "Контактный номер телефона"],
        ["delivery_address", "str", "Полный адрес доставки букета"],
        ["total_price", "decimal", "Итоговая сумма заказа"],
        ["status", "str", "Статус: Новый, В обработке, Доставлен, Отменён"],
        ["delivery_date", "datetime", "Желаемая дата и время доставки"],
        ["created_at", "datetime", "Дата и время оформления заказа"],
    ],
    widths=[3.6, 3.0, 9.9],
)

doc.add_heading("2.3 Сущность «Позиция заказа»", level=2)
p("Промежуточная таблица OrderItem связывает заказы и букеты и хранит количество "
  "экземпляров каждого букета в заказе.")
table(
    ["Поле", "Тип данных", "Описание"],
    [
        ["id", "int", "Уникальный идентификатор позиции"],
        ["order_id", "int (FK)", "Ссылка на заказ"],
        ["bouquet_id", "int (FK)", "Ссылка на букет"],
        ["quantity", "int", "Количество экземпляров букета"],
        ["unit_price", "decimal", "Цена за штуку на момент оформления"],
    ],
    widths=[3.6, 3.0, 9.9],
)
p("Поле unit_price фиксирует цену на момент оформления заказа: если прайс изменится, "
  "история уже оформленных заказов останется корректной. На пару (order_id, "
  "bouquet_id) наложено ограничение уникальности, поэтому один и тот же букет "
  "не может встречаться в заказе двумя отдельными строками.", space_after=6)

doc.add_heading("2.4 Сущность «Пользователь (Клиент)»", level=2)
p("Необходима для авторизации и отслеживания истории заказов клиента.")
table(
    ["Поле", "Тип данных", "Описание"],
    [
        ["id", "int", "Уникальный идентификатор пользователя"],
        ["email", "str", "Электронная почта (логин)"],
        ["password_hash", "str", "Хэш пароля для безопасности"],
        ["full_name", "str", "ФИО клиента"],
        ["phone", "str", "Номер телефона"],
    ],
    widths=[3.6, 3.0, 9.9],
)

doc.add_heading("2.5 Связи между сущностями", level=2)
p("Между сущностями установлены следующие связи:")
bullets([
    "Пользователь (1) — Заказ (M): один пользователь может оформить множество заказов. "
    "Реализуется внешним ключом user в модели Order; связь необязательная, поэтому "
    "заказ может оформить и незарегистрированный клиент.",
    "Заказ (M) — Букет (M): один заказ может содержать несколько букетов, один букет "
    "может входить в разные заказы. Реализуется через промежуточную таблицу OrderItem "
    "с полями order_id, bouquet_id, quantity.",
])
picture(IMG / "er-diagram.png", width_cm=16.4)
caption("Рисунок 1 — ER-диаграмма предметной области «Заказ цветов»")

# -------------------------------------------------------------- 3 архитектура
doc.add_heading("3 Архитектура Django-проекта", level=1)
doc.add_heading("3.1 Используемый стек", level=2)
table(
    ["Компонент", "Технология", "Назначение"],
    [
        ["Язык", "Python 3.12", "Серверная логика приложения"],
        ["Фреймворк", "Django 5.2", "Маршрутизация, ORM, шаблоны, админ-панель"],
        ["База данных", "SQLite", "Хранение каталога, заказов и пользователей"],
        ["Фронтенд", "HTML, CSS (Django Templates)", "Шаблоны страниц и оформление"],
        ["Контроль версий", "Git, GitHub", "Хранение исходного кода проекта"],
    ],
    widths=[3.4, 5.4, 7.7],
)
p("Выбор Django обусловлен встроенными механизмами: ORM избавляет от ручных SQL-"
  "запросов, система шаблонов отделяет разметку от логики, а административная "
  "панель создаётся автоматически на основе моделей и сразу позволяет управлять "
  "каталогом и заказами.")

doc.add_heading("3.2 Структура проекта", level=2)
table(
    ["Путь", "Назначение"],
    [
        ["config/settings.py", "Настройки: приложения, БД, шаблоны, локализация, статика"],
        ["config/urls.py", "Подключение админ-панели и маршрутов приложения shop"],
        ["shop/models.py", "Модели User, Bouquet, Order, OrderItem"],
        ["shop/urls.py", "Маршруты всех страниц (app_name = «shop»)"],
        ["shop/views.py", "Представления (прототипы) страниц"],
        ["shop/forms.py", "Формы регистрации и оформления заказа"],
        ["shop/cart.py", "Корзина покупателя на основе сессии"],
        ["shop/admin.py", "Настройка административной панели"],
        ["shop/templates/shop/", "Шаблоны страниц приложения"],
        ["templates/base.html", "Базовый шаблон (шапка, меню, подвал)"],
        ["static/css/style.css", "Оформление сайта"],
        ["shop/management/commands/seed_demo.py", "Заполнение базы демонстрационными данными"],
        ["PAGES.md, README.md", "Список страниц и инструкция по запуску"],
    ],
    widths=[6.4, 10.1],
    size=10.5,
)

doc.add_heading("3.3 Ключевые настройки", level=2)
p("В файле config/settings.py указаны приложение shop, каталог шаблонов, статика, "
  "русская локализация и собственная модель пользователя с входом по email:")
code("""
INSTALLED_APPS = [..., "shop.apps.ShopConfig"]
TEMPLATES[0]["DIRS"] = [BASE_DIR / "templates"]
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
STATICFILES_DIRS = [BASE_DIR / "static"]
AUTH_USER_MODEL = "shop.User"
LOGIN_URL = "shop:login"
LOGIN_REDIRECT_URL = "shop:profile"
""")
p("Модель User наследуется от AbstractUser, поле username отключено, а в качестве "
  "логина используется email (USERNAME_FIELD = «email»). Пароль хранится только в "
  "виде хэша: его вычисляет встроенная функция set_password().")

# ------------------------------------------------------------ 4 список страниц
doc.add_heading("4 Список страниц приложения", level=1)
p("Все страницы описаны в файле shop/urls.py и имеют собственное имя маршрута, что "
  "позволяет строить ссылки через тег {% url %} и не дублировать адреса в шаблонах.")
table(
    ["№", "Страница", "Адрес (URL)", "Доступ", "Описание"],
    [
        ["1", "Главная", "/", "все", "Приветствие, категории, хиты продаж, порядок заказа"],
        ["2", "Каталог", "/catalog/", "все", "Сетка карточек, поиск, фильтр, сортировка"],
        ["3", "Карточка букета", "/bouquet/<id>/", "все", "Фото, состав, цена, наличие, похожие"],
        ["4", "Корзина", "/cart/", "все", "Позиции, количество, итоговая сумма"],
        ["5", "Добавить в корзину", "/cart/add/<id>/", "все", "POST-запрос добавления букета"],
        ["6", "Изменить количество", "/cart/update/<id>/", "все", "POST-запрос изменения количества"],
        ["7", "Удалить из корзины", "/cart/remove/<id>/", "все", "POST-запрос удаления позиции"],
        ["8", "Оформление заказа", "/checkout/", "все", "Форма контактов, адреса и времени"],
        ["9", "Заказ оформлен", "/order/<id>/success/", "все", "Номер, состав и сумма заказа"],
        ["10", "Мои заказы", "/orders/", "клиент", "История заказов со статусами"],
        ["11", "Детали заказа", "/orders/<id>/", "владелец", "Состав и отслеживание статуса"],
        ["12", "Вход", "/login/", "гость", "Авторизация по email и паролю"],
        ["13", "Регистрация", "/register/", "гость", "Email, ФИО, телефон, пароль"],
        ["14", "Выход", "/logout/", "клиент", "Завершение сессии (POST)"],
        ["15", "Личный кабинет", "/profile/", "клиент", "Данные клиента и последние заказы"],
        ["16", "О нас", "/about/", "все", "Информация о магазине и доставке"],
        ["17", "Контакты", "/contacts/", "все", "Адрес, телефон, режим работы, форма"],
        ["18", "Админ-панель", "/admin/", "персонал", "Управление букетами и заказами"],
        ["19", "Ошибка 404", "любой неверный", "все", "Страница «не найдено»"],
        ["20", "Ошибка 500", "при сбое", "все", "Страница внутренней ошибки"],
    ],
    widths=[1.1, 3.9, 4.4, 2.2, 4.9],
    size=9.5,
)
p("Параметры каталога передаются через строку запроса: q — поиск, category — "
  "категория, sort — режим сортировки (price_asc, price_desc, new). Изменяющие "
  "запросы выполняются только методом POST и защищены CSRF-токеном.")

page_break()

# -------------------------------------------- 5 маршрутизация и представления
doc.add_heading("5 Маршрутизация и представления", level=1)
p("Маршруты приложения заданы в файле shop/urls.py. Каждый маршрут связывает адрес "
  "с функцией-представлением и получает имя для использования в шаблонах:")
code("""
app_name = "shop"

urlpatterns = [
    path("", views.home, name="home"),
    path("catalog/", views.catalog, name="catalog"),
    path("bouquet/<int:pk>/", views.bouquet_detail, name="bouquet_detail"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:pk>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/success/", views.order_success, name="order_success"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("about/", views.about, name="about"),
    path("contacts/", views.contacts, name="contacts"),
]
""")
p("Соответствие «страница — представление — шаблон» приведено в таблице 1.")
p("Таблица 1 — Представления и шаблоны страниц", indent=0, italic=True, size=12, space_after=4)
table(
    ["Представление", "Шаблон", "Назначение"],
    [
        ["home", "shop/home.html", "Главная страница с хитами каталога"],
        ["catalog", "shop/catalog.html", "Каталог с поиском, фильтром и сортировкой"],
        ["bouquet_detail", "shop/bouquet_detail.html", "Карточка букета и похожие позиции"],
        ["cart_detail", "shop/cart.html", "Содержимое корзины и итоговая сумма"],
        ["cart_add / cart_update / cart_remove", "— (redirect)", "Изменение корзины и возврат"],
        ["checkout", "shop/checkout.html", "Форма заказа и сводка по корзине"],
        ["order_success", "shop/order_success.html", "Подтверждение оформленного заказа"],
        ["order_list", "shop/order_list.html", "История заказов клиента"],
        ["order_detail", "shop/order_detail.html", "Детали и статус заказа"],
        ["login_view / register / logout_view", "shop/login.html, shop/register.html", "Авторизация"],
        ["profile", "shop/profile.html", "Личный кабинет"],
        ["about / contacts", "shop/about.html, shop/contacts.html", "Информационные страницы"],
        ["page_not_found / server_error", "404.html, 500.html", "Страницы ошибок"],
    ],
    widths=[5.6, 6.4, 4.5],
    size=10,
)

doc.add_heading("5.1 Пример представления", level=2)
p("Ниже приведён прототип представления каталога: он читает параметры запроса и "
  "формирует выборку из базы данных.")
code("""
def catalog(request):
    bouquets = Bouquet.objects.all()
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "")

    if query:
        bouquets = bouquets.filter(Q(name__icontains=query) |
                                   Q(description__icontains=query) |
                                   Q(composition__icontains=query))
    if category:
        bouquets = bouquets.filter(category=category)

    sort_options = {"price_asc": "price", "price_desc": "-price"}
    bouquets = bouquets.order_by(sort_options.get(sort, "-created_at"))

    return render(request, "shop/catalog.html", {
        "bouquets": bouquets,
        "categories": Bouquet.Category.choices,
        "query": query,
        "selected_category": category,
        "total_found": bouquets.count(),
    })
""")

page_break()

# ------------------------------------------------- 6 реализованная функциональность
doc.add_heading("6 Реализованная функциональность", level=1)

doc.add_heading("6.1 Корзина покупателя", level=2)
p("Корзина хранится в сессии пользователя, а не в базе данных: до оформления заказа "
  "она представляет собой временные данные. Класс Cart из файла shop/cart.py "
  "инкапсулирует работу со словарём сессии и подсчёт суммы.")
code("""
class Cart:
    def __init__(self, request):
        self.session = request.session
        self.cart = self.session.get("cart") or self.session.setdefault("cart", {})

    def add(self, bouquet, quantity=1):
        item = self.cart.setdefault(str(bouquet.pk),
                                    {"quantity": 0, "price": str(bouquet.price)})
        item["quantity"] += int(quantity)
        self.save()

    def get_total_price(self):
        return sum((item["subtotal"] for item in self), start=Decimal("0.00"))
""")

doc.add_heading("6.2 Оформление заказа", level=2)
p("Оформление заказа выполняется в одной транзакции: создаётся заказ, затем позиции "
  "OrderItem с зафиксированными ценами, после чего итоговая сумма пересчитывается "
  "по позициям. Если на любом шаге возникает ошибка, изменения отменяются целиком.")
code("""
if form.is_valid():
    with transaction.atomic():
        order = form.save(commit=False)
        order.user = request.user if request.user.is_authenticated else None
        order.status = Order.Status.NEW
        order.save()
        for item in cart:
            OrderItem.objects.create(order=order, bouquet=item["bouquet"],
                                     quantity=item["quantity"],
                                     unit_price=item["price"])
        order.recalculate_total()   # sum(item.subtotal for item in items)
        cart.clear()
    return redirect("shop:order_success", pk=order.pk)
""")

doc.add_heading("6.3 Авторизация и личный кабинет", level=2)
p("Регистрация выполняется формой RegisterForm на основе UserCreationForm: пароль "
  "проверяется встроенными валидаторами и сохраняется в виде хэша. Для страниц "
  "личного кабинета и истории заказов используется декоратор @login_required: "
  "неавторизованный посетитель перенаправляется на страницу входа с параметром next.")
p("Представление order_detail дополнительно проверяет владельца заказа: если заказ "
  "принадлежит другому пользователю, посетитель получает сообщение об ошибке и "
  "перенаправляется в список своих заказов.")

doc.add_heading("6.4 Административная панель", level=2)
p("Все модели зарегистрированы в shop/admin.py. Для букетов настроены список с "
  "фильтрами по категории и наличию, поиск и редактирование цены прямо в списке. "
  "Для заказов используется встроенная форма позиций (OrderItemInline), что "
  "позволяет видеть состав заказа на одной странице.")

page_break()

# ------------------------------------------------------- 7 результаты работы
doc.add_heading("7 Результаты работы приложения", level=1)
p("Ниже приведены скриншоты основных страниц приложения, полученные при запущенном "
  "сервере разработки с демонстрационными данными (8 букетов, тестовые клиент и "
  "администратор).")

for i, (name, text) in enumerate([
    ("01-home.png", "Главная страница: приветственный блок, категории и хиты продаж"),
    ("02-catalog.png", "Каталог букетов с фильтром по категории «Свадебные»"),
    ("03-bouquet.png", "Карточка букета: описание, состав, цена и добавление в корзину"),
    ("04-cart.png", "Корзина: позиции, количество и автоматически рассчитанная сумма"),
    ("05-checkout.png", "Оформление заказа: контакты, адрес, время доставки и сводка"),
    ("07-success.png", "Страница подтверждения: номер заказа, состав и итоговая сумма"),
    ("06-orders.png", "История заказов клиента со статусами"),
    ("09-login.png", "Страница входа по электронной почте"),
    ("10-register.png", "Страница регистрации нового клиента"),
    ("08-admin.png", "Административная панель: список букетов с фильтрами"),
], start=2):
    picture(SHOTS / name, width_cm=12.6)
    caption(f"Рисунок {i} — {text}")

page_break()

# ------------------------------------------------------- 8 запуск и репозиторий
doc.add_heading("8 Запуск проекта и репозиторий", level=1)
p("Исходный код проекта размещён в публичном репозитории GitHub:")
p("https://github.com/wangxiwang0912/flower_shop", indent=0, bold=True)
p("Порядок локального запуска:")
code("""
git clone https://github.com/wangxiwang0912/flower_shop.git
cd flower_shop
python -m venv .venv
.venv\\Scripts\\activate          # Windows
source .venv/bin/activate        # Linux / macOS
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # демонстрационные данные
python manage.py runserver
""")
p("После запуска сайт доступен по адресу http://127.0.0.1:8000/, административная "
  "панель — http://127.0.0.1:8000/admin/. Тестовые учётные записи, создаваемые "
  "командой seed_demo: администратор admin@flowershop.ru (пароль admin12345) и "
  "клиент client@flowershop.ru (пароль client12345).")
p("В репозитории хранятся только исходные файлы: виртуальное окружение и файл базы "
  "данных db.sqlite3 исключены через .gitignore, поэтому база создаётся командами "
  "migrate и seed_demo на компьютере проверяющего.")

# ---------------------------------------------------------------- заключение
doc.add_heading("Заключение", level=1)
p("В ходе выполнения заданий 1–2 спроектирована предметная область «заказ цветов» "
  "и разработан работающий прототип веб-приложения на фреймворке Django. "
  "Спроектированы четыре сущности и связи между ними, включая связь «многие ко "
  "многим» через промежуточную таблицу позиций заказа. Реализованы 20 страниц: "
  "каталог с поиском и фильтрацией, карточка товара, корзина, оформление заказа с "
  "автоматическим расчётом суммы, регистрация и авторизация, история и отслеживание "
  "заказов, информационные страницы и страницы ошибок. Проект загружен в "
  "git-репозиторий и может быть развёрнут на другом компьютере тремя командами.")
p("Дальнейшее развитие связано с приёмом онлайн-оплаты, уведомлениями клиента и "
  "флориста, загрузкой собственных фотографий букетов, а также с покрытием "
  "представлений автоматическими тестами.")

page_break()

# ---------------------------------------------------------------- приложение
doc.add_heading("Приложение А. Фрагмент файла models.py", level=1)
code("""
class Bouquet(models.Model):
    class Category(models.TextChoices):
        WEDDING = "Свадебные", "Свадебные"
        MARCH8 = "8 Марта", "8 Марта"
        BIRTHDAY = "День рождения", "День рождения"
        NO_REASON = "Без повода", "Без повода"
        AUTHOR = "Авторские", "Авторские"

    name = models.CharField("Название букета", max_length=120)
    description = models.TextField("Описание композиции", blank=True)
    price = models.DecimalField("Стоимость, руб.", max_digits=10, decimal_places=2)
    composition = models.JSONField("Состав букета", default=list, blank=True)
    image_url = models.URLField("Ссылка на фотографию", blank=True)
    in_stock = models.BooleanField("В наличии", default=True)
    category = models.CharField("Категория", max_length=40,
                                choices=Category.choices,
                                default=Category.NO_REASON)
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)
""")
code("""
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    bouquet = models.ForeignKey(Bouquet, on_delete=models.PROTECT,
                                related_name="order_items")
    quantity = models.PositiveIntegerField("Количество", default=1)
    unit_price = models.DecimalField("Цена за штуку, руб.", max_digits=10,
                                     decimal_places=2)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["order", "bouquet"],
                                               name="unique_bouquet_in_order")]

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
""")

out = ROOT / "docs" / "Отчёт_задания_1-2_заказ_цветов.docx"
doc.save(out)
print("saved:", out, round(out.stat().st_size / 1024), "КБ")