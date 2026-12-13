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



# ---------------------------------------------------------------- 助手 ----
def title_page(subtitle, topic):
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=10)
    p("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
    p("Российской Федерации", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p("Кафедра информационных технологий", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
    for _ in range(4):
        p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p("ОТЧЁТ", bold=True, size=22, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p(subtitle, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p(topic, bold=True, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p("Дисциплина: «Веб-программирование»", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    for _ in range(5):
        p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p("Выполнил(а): ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
    p("Группа: ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
    p("Проверил(а): ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, size=13)
    for _ in range(2):
        p(align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
    p("2026 г.", align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, size=13)
    page_break()


title_page("по заданию 3 «Модели приложения»",
           "Разработка веб-приложения для заказа цветов: модели данных")

doc.add_heading("Содержание", level=1)
for line in [
    "1 Цель работы",
    "2 Состав моделей приложения",
    "3 Описание моделей",
    "4 Связи между моделями",
    "5 Миграции базы данных",
    "6 Регистрация моделей в административной панели",
    "7 Проверка моделей через ORM",
    "8 Выводы",
    "Приложение А. Полный листинг shop/models.py",
]:
    p(line, indent=0, space_after=4)
page_break()

# -------------------------------------------------------------------- 1 ----
doc.add_heading("1 Цель работы", level=1)
p("Цель работы — спроектировать и реализовать модели данных веб-приложения для "
  "заказа цветов средствами объектно-реляционного отображения (ORM) фреймворка "
  "Django, создать миграции базы данных и зарегистрировать модели в "
  "административной панели.")
p("Модели описывают четыре сущности предметной области: «Букет», «Заказ», "
  "«Позиция заказа» и «Пользователь». Модель — это класс Python, наследующий "
  "django.db.models.Model; каждое поле класса становится столбцом таблицы, а "
  "сам класс — таблицей в базе данных. Django автоматически создаёт таблицы по "
  "описанию моделей с помощью механизма миграций.")
p("Все модели размещены в файле shop/models.py приложения shop. Имена таблиц в "
  "SQLite формируются автоматически по шаблону «имя_приложения_имя_модели»: "
  "shop_bouquet, shop_order, shop_orderitem, shop_user.")

# -------------------------------------------------------------------- 2 ----
doc.add_heading("2 Состав моделей приложения", level=1)
p("В приложении объявлены четыре модели, связанные между собой.")
table(
    ["Модель", "Назначение", "Количество полей", "Таблица в БД"],
    [
        ["User", "Пользователь (клиент и администратор)", "12", "shop_user"],
        ["Bouquet", "Букет (товар каталога)", "9", "shop_bouquet"],
        ["Order", "Заказ клиента", "10", "shop_order"],
        ["OrderItem", "Позиция заказа (связь M:N)", "5", "shop_orderitem"],
    ],
    widths=[3.2, 7.0, 3.0, 3.3],
)
p("Модели объявлены в следующем порядке: User, Bouquet, Order, OrderItem. Порядок "
  "важен для читаемости, но не для работы ORM: Django разрешает ссылаться на "
  "модели по строкам и по классам.")

# -------------------------------------------------------------------- 3 ----
doc.add_heading("3 Описание моделей", level=1)

doc.add_heading("3.1 Модель User (пользователь)", level=2)
p("Модель наследуется от AbstractUser и переопределяет способ входа: логином "
  "служит электронная почта, а поле username отключено. Пароль хранится только "
  "в виде хэша: его вычисляет метод set_password(), поэтому поле в базе данных "
  "называется password и содержит строку вида pbkdf2_sha256$...")
table(
    ["Поле", "Тип поля Django", "Описание"],
    [
        ["id", "BigAutoField (PK)", "Уникальный идентификатор"],
        ["email", "EmailField (unique)", "Электронная почта — логин"],
        ["password", "CharField", "Хэш пароля"],
        ["full_name", "CharField(150)", "ФИО клиента"],
        ["phone", "CharField(20)", "Номер телефона"],
        ["is_active, is_staff, is_superuser", "BooleanField", "Права доступа (от AbstractUser)"],
        ["date_joined, last_login", "DateTimeField", "Даты регистрации и входа"],
    ],
    widths=[5.2, 4.6, 6.7],
    size=10,
)
p("USERNAME_FIELD = «email» указывает Django, по какому полю выполнять "
  "аутентификацию. Для создания пользователей из кода используется собственный "
  "менеджер UserManager, унаследованный от BaseUserManager: он умеет создавать "
  "обычных пользователей и суперпользователей командой createsuperuser.")

doc.add_heading("3.2 Модель Bouquet (букет)", level=2)
p("Модель описывает товар каталога. Поле category использует TextChoices — "
  "перечисление допустимых категорий, которое одновременно служит списком "
  "значений для выпадающего списка в админ-панели.")
table(
    ["Поле", "Тип поля Django", "Описание"],
    [
        ["id", "BigAutoField (PK)", "Уникальный идентификатор букета"],
        ["name", "CharField(120)", "Название букета"],
        ["description", "TextField", "Описание композиции"],
        ["price", "DecimalField(10, 2)", "Стоимость в рублях"],
        ["composition", "JSONField", "Состав — список строк"],
        ["image_url", "URLField", "Ссылка на фотографию"],
        ["in_stock", "BooleanField", "Наличие на складе"],
        ["category", "CharField (choices)", "Категория товара"],
        ["created_at", "DateTimeField", "Дата добавления (auto_now_add)"],
    ],
    widths=[4.2, 4.8, 7.5],
    size=10,
)
p("Дополнительно в модели определены: свойство composition_text, возвращающее "
  "состав одной строкой для вывода в шаблоне, и метод get_absolute_url(), "
  "который строит адрес карточки букета через reverse().")

doc.add_heading("3.3 Модель Order (заказ)", level=2)
p("Модель хранит информацию об оформленном заказе. Внешний ключ user "
  "необязательный (null=True, blank=True): заказ может оформить и "
  "незарегистрированный посетитель, тогда поле остаётся пустым. При удалении "
  "пользователя заказ сохраняется (on_delete=SET_NULL).")
table(
    ["Поле", "Тип поля Django", "Описание"],
    [
        ["id", "BigAutoField (PK)", "Номер заказа"],
        ["user", "ForeignKey(User, SET_NULL)", "Клиент, оформивший заказ"],
        ["customer_name", "CharField(150)", "Имя и фамилия клиента"],
        ["phone", "CharField(20)", "Контактный телефон"],
        ["delivery_address", "CharField(255)", "Адрес доставки"],
        ["total_price", "DecimalField(10, 2)", "Итоговая сумма"],
        ["status", "CharField (choices)", "Новый / В обработке / Доставлен / Отменён"],
        ["delivery_date", "DateTimeField", "Желаемые дата и время доставки"],
        ["created_at", "DateTimeField", "Дата оформления (auto_now_add)"],
        ["comment", "TextField", "Комментарий к заказу"],
    ],
    widths=[4.2, 4.8, 7.5],
    size=10,
)
p("Метод recalculate_total() пересчитывает итоговую сумму по позициям заказа и "
  "сохраняет её в поле total_price. Так сумма всегда согласована с составом "
  "заказа, даже если цена букета изменилась после оформления.")

doc.add_heading("3.4 Модель OrderItem (позиция заказа)", level=2)
p("Промежуточная модель реализует связь «многие ко многим» между заказами и "
  "букетами и хранит количество экземпляров. Именно она превращает связь M:N в "
  "две связи «один ко многим».")
table(
    ["Поле", "Тип поля Django", "Описание"],
    [
        ["id", "BigAutoField (PK)", "Идентификатор позиции"],
        ["order", "ForeignKey(Order, CASCADE)", "Заказ"],
        ["bouquet", "ForeignKey(Bouquet, PROTECT)", "Букет"],
        ["quantity", "PositiveIntegerField", "Количество"],
        ["unit_price", "DecimalField(10, 2)", "Цена за штуку на момент заказа"],
    ],
    widths=[4.2, 5.6, 6.7],
    size=10,
)
p("На пару полей (order, bouquet) наложено ограничение UniqueConstraint: один и "
  "тот же букет не может встречаться в заказе двумя строками, количество "
  "хранится в поле quantity. Разные значения on_delete выбраны осознанно: "
  "CASCADE для заказа — удаление заказа удаляет его позиции, PROTECT для букета — "
  "нельзя удалить букет, который уже входит в заказы, иначе будет потеряна "
  "история продаж.")
code("""
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    bouquet = models.ForeignKey(Bouquet, on_delete=models.PROTECT,
                                related_name="order_items")
    quantity = models.PositiveIntegerField("Количество", default=1)
    unit_price = models.DecimalField("Цена за штуку, руб.", max_digits=10,
                                     decimal_places=2)

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"
        constraints = [models.UniqueConstraint(fields=["order", "bouquet"],
                                               name="unique_bouquet_in_order")]

    @property
    def subtotal(self):
        return self.unit_price * self.quantity
""")

page_break()

# -------------------------------------------------------------------- 4 ----
doc.add_heading("4 Связи между моделями", level=1)
p("Между моделями установлены три связи, которые в терминах базы данных "
  "реализуются через внешние ключи:")
bullets([
    "User (1) — Order (M): один пользователь оформляет много заказов; в модели "
    "Order поле user с on_delete=SET_NULL, related_name=«orders».",
    "Order (1) — OrderItem (M): заказ состоит из множества позиций; related_name="
    "«items» позволяет обращаться к ним как order.items.all().",
    "Bouquet (1) — OrderItem (M): букет входит во множество позиций; "
    "related_name=«order_items».",
])
p("Пара related_name превращает обращение к связанным объектам в удобный "
  "атрибут: например, request.user.orders.all() возвращает все заказы клиента, "
  "а order.items.all() — все позиции заказа.")
picture(IMG / "er-diagram.png", width_cm=16.0)
caption("Рисунок 1 — Связи между моделями приложения")

# -------------------------------------------------------------------- 5 ----
doc.add_heading("5 Миграции базы данных", level=1)
p("Миграции — это файлы Python, которые описывают изменения схемы базы данных, "
  "построенные по моделям. Django создаёт их командой makemigrations и применяет "
  "командой migrate. Для приложения shop существует одна миграция — 0001_initial, "
  "она создаёт все четыре таблицы.")
code("""
python manage.py makemigrations      # создать миграции по моделям
python manage.py migrate             # применить миграции к базе данных
python manage.py showmigrations shop # список миграций приложения
python manage.py makemigrations --check --dry-run
""")
p("Последняя команда проверяет, что модели и миграции согласованы: если в модели "
  "внесены изменения, но миграция не создана, команда завершится с ошибкой. "
  "Для текущего состояния проекта она выводит «No changes detected», а "
  "showmigrations показывает применённую миграцию:")
code("""
$ python manage.py makemigrations --check --dry-run
No changes detected

$ python manage.py showmigrations shop
shop
 [X] 0001_initial
""")
p("Фрагмент файла миграции shop/migrations/0001_initial.py показывает, как "
  "описание модели превращается в операции схемы базы данных:")
code("""
operations = [
    migrations.CreateModel(
        name="Bouquet",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True,
                                       serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=120, verbose_name="Название букета")),
            ("price", models.DecimalField(decimal_places=2, max_digits=10,
                                          verbose_name="Стоимость, руб.")),
            ("composition", models.JSONField(blank=True, default=list,
                                             verbose_name="Состав букета")),
            ("in_stock", models.BooleanField(default=True, verbose_name="В наличии")),
            ...
        ],
        options={"verbose_name": "Букет", "ordering": ["-created_at"]},
    ),
    ...
]
""")

page_break()

# -------------------------------------------------------------------- 6 ----
doc.add_heading("6 Регистрация моделей в административной панели", level=1)
p("Все модели зарегистрированы в файле shop/admin.py. Для модели Bouquet настроены "
  "список с фильтрами по категории и наличию, поиск и редактирование цены прямо "
  "в списке (list_editable). Для заказов используется встроенная форма позиций "
  "OrderItemInline, поэтому состав заказа виден на одной странице.")
code("""
@admin.register(Bouquet)
class BouquetAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "in_stock", "created_at")
    list_filter = ("category", "in_stock")
    search_fields = ("name", "description")
    list_editable = ("price", "in_stock")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("unit_price",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone", "status", "total_price",
                    "delivery_date", "created_at")
    list_filter = ("status", "created_at")
    inlines = [OrderItemInline]
    readonly_fields = ("total_price", "created_at")
""")
picture(SHOTS / "08-admin.png", width_cm=15.0)
caption("Рисунок 2 — Список букетов в административной панели")

# -------------------------------------------------------------------- 7 ----
doc.add_heading("7 Проверка моделей через ORM", level=1)
p("Работоспособность моделей проверена запросами через оболочку Django "
  "(python manage.py shell) на базе с демонстрационными данными: 8 букетов, "
  "3 заказа, 2 пользователя. Ниже приведены запросы и полученные результаты.")
code(open("/tmp/orm_demo.txt", encoding="utf-8").read().strip())
p("Запросы демонстрируют четыре возможности ORM, использованные в приложении: "
  "фильтрацию по полю (filter), сортировку (order_by), агрегацию через "
  "count() и обращение к связанным объектам (items.count()). Значение "
  "Decimal('1990.00') показывает, что денежные суммы хранятся точно, без "
  "ошибок округления.")

# -------------------------------------------------------------------- 8 ----
doc.add_heading("8 Выводы", level=1)
p("В рамках задания 3 спроектированы и реализованы четыре модели данных: "
  "пользователь, букет, заказ и позиция заказа. Модели описывают все поля "
  "предметной области, имеют осмысленные verbose_name для русскоязычного "
  "интерфейса, связи «один ко многим» и «многие ко многим» через промежуточную "
  "модель, ограничение уникальности и методы для вычисляемых значений.")
p("По моделям создана и применена миграция 0001_initial, все модели "
  "зарегистрированы в административной панели, работа с данными проверена "
  "запросами через ORM. Модели используются представлениями приложения: "
  "каталог выбирает букеты, корзина хранит только их идентификаторы, а "
  "оформление заказа создаёт записи Order и OrderItem в одной транзакции.")

page_break()

doc.add_heading("Приложение А. Полный листинг shop/models.py", level=1)
code(pathlib.Path("shop/models.py").read_text(encoding="utf-8"))

out = ROOT / "docs" / "Отчёт_задание_3_модели_приложения.docx"
doc.save(out)
print("saved:", out, round(out.stat().st_size / 1024), "КБ")
