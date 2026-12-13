"""Сборка отчёта по заданию 4 (пользователи приложения) в формате .docx (python-docx)."""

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


title_page("по заданию 4 «Пользователи приложения»",
           "Разработка веб-приложения для заказа цветов:\n"
           "аутентификация, авторизация и личный кабинет")

doc.add_heading("Содержание", level=1)
for line in [
    "1 Цель работы",
    "2 Пользователи и роли приложения",
    "3 Модель пользователя",
    "4 Регистрация",
    "5 Аутентификация: вход и выход",
    "6 Разграничение доступа",
    "7 Личный кабинет",
    "8 Практическая проверка",
    "9 Выводы",
    "Приложение А. Листинги кода",
]:
    p(line, indent=0)
page_break()

# ------------------------------------------------------------------ 1 ------
doc.add_heading("1 Цель работы", level=1)
p("Цель задания — добавить в веб-приложение для заказа цветов подсистему "
  "пользователей: регистрацию, вход в систему, хранение паролей, разделение "
  "посетителей на роли и разграничение доступа к страницам, а также личный "
  "кабинет с редактированием личных данных и сменой пароля.")
p("Задачи работы:")
bullets([
    "описать состав пользователей и их права в приложении;",
    "реализовать регистрацию клиента и аутентификацию по email и паролю;",
    "ограничить доступ к закрытым страницам средствами Django;",
    "реализовать личный кабинет: просмотр и редактирование данных, смена пароля;",
    "проверить разграничение доступа и хранение паролей на практике.",
])
p("Работа выполнена на базе проекта Django 5.2 с моделью пользователя, "
  "унаследованной от AbstractUser, и собственной формой регистрации. "
  "По сравнению с заданием 3 в проект добавлены две страницы: "
  "«Редактирование данных профиля» и «Смена пароля».")

# ------------------------------------------------------------------ 2 ------
doc.add_heading("2 Пользователи и роли приложения", level=1)
p("В приложении три категории пользователей. Они различаются не отдельными "
  "классами, а стандартными флагами Django (is_staff, is_superuser), поэтому "
  "создание новой роли сводится к выдаче прав в административной панели.")
table(
    ["Роль", "Как получается", "Что может делать"],
    [
        ["Гость", "не авторизован", "каталог, карточка букета, корзина, оформление заказа, регистрация, вход"],
        ["Клиент", "регистрация или созданный администратором пользователь", "всё, что гость, плюс личный кабинет, свои заказы, редактирование профиля, смена пароля"],
        ["Администратор", "is_staff = True (суперпользователь: is_superuser)", "полный доступ к /admin/: букеты, заказы, позиции заказов, пользователи и группы"],
    ],
    [3.2, 5.6, 7.7],
    size=11,
)
p("Гость может оформить заказ без регистрации — это осознанное решение: "
  "в цветочном магазине покупатель часто не хочет создавать аккаунт ради "
  "одного букета. Заказ при этом сохраняется без привязки к пользователю "
  "(поле user = NULL), а после регистрации история заказов начинает "
  "накапливаться в личном кабинете.", indent=1.25)

# ------------------------------------------------------------------ 3 ------
doc.add_heading("3 Модель пользователя", level=1)
p("Модель User наследуется от AbstractUser, но поле username удалено, "
  "а роль логина играет email. Это соответствует предметной области: клиент "
  "магазина помнит свою почту, а не придуманный логин, и почта одновременно "
  "служит каналом связи при доставке.")
table(
    ["Поле", "Тип поля Django", "Назначение"],
    [
        ["id", "BigAutoField", "первичный ключ"],
        ["email", "EmailField, unique", "логин и контакт, USERNAME_FIELD"],
        ["password", "CharField(128)", "хэш пароля, а не сам пароль"],
        ["full_name", "CharField(150)", "ФИО для доставки"],
        ["phone", "CharField(20)", "телефон для связи курьера"],
        ["is_active", "BooleanField", "блокировка без удаления"],
        ["is_staff", "BooleanField", "доступ в административную панель"],
        ["is_superuser", "BooleanField", "все права без явного назначения"],
        ["last_login", "DateTimeField", "время последнего входа"],
        ["date_joined", "DateTimeField", "дата регистрации"],
        ["first_name, last_name", "CharField(150)", "стандартные поля AbstractUser, в интерфейсе не используются"],
        ["groups, user_permissions", "M2M", "стандартные права Django"],
    ],
    [3.6, 4.4, 8.5],
    size=10,
)
p("Собственный менеджер UserManager переопределяет создание пользователя: "
  "он нормализует email и вызывает set_password(), поэтому пароль попадает "
  "в базу уже в виде хэша. Метод create_superuser дополнительно выставляет "
  "is_staff и is_superuser — так работает команда createsuperuser и наш "
  "демонстрационный набор данных seed_demo.")
code('''
class User(AbstractUser):
    username = None
    email = models.EmailField("Электронная почта", unique=True)
    full_name = models.CharField("ФИО", max_length=150, blank=True)
    phone = models.CharField("Телефон", max_length=20, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()
''')
p("В настройках проекта модель подключается через AUTH_USER_MODEL = "
  "\"shop.User\"; это надо было сделать до первой миграции, иначе Django "
  "создал бы стандартную таблицу auth_user и заменить её позже было бы "
  "крайне трудоёмко.")

# ------------------------------------------------------------------ 4 ------
doc.add_heading("4 Регистрация", level=1)
p("Регистрация построена на стандартной форме UserCreationForm, расширенной "
  "полями full_name и phone. Форма сама проверяет совпадение паролей, "
  "минимальную длину и «похожесть» пароля на личные данные, а мы добавляем "
  "проверку уникальности email без учёта регистра.")
code('''
class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "full_name", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Такая почта уже зарегистрирована.")
        return email
''')
p("После успешного сохранения представление сразу выполняет вход "
  "(auth_login), поэтому новый клиент не вводит пароль второй раз, и "
  "переадресует его в личный кабинет.")
picture(SHOTS / "10-register.png", 13.4)
caption("Рисунок 1 — Страница регистрации: email, ФИО, телефон, пароль")

# ------------------------------------------------------------------ 5 ------
doc.add_heading("5 Аутентификация: вход и выход", level=1)
p("Вход выполняет AuthenticationForm: она принимает email и пароль, "
  "находит пользователя по USERNAME_FIELD, проверяет хэш через "
  "check_password() и, если всё верно, создаёт сессию. Идентификатор сессии "
  "хранится в cookie sessionid с флагами HttpOnly и SameSite=Lax, а сами "
  "данные сессии — на сервере, в таблице django_session.")
code('''
def login_view(request):
    if request.user.is_authenticated:
        return redirect("shop:profile")
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        return redirect(request.GET.get("next") or "shop:profile")
    return render(request, "shop/login.html", {"form": form})
''')
p("Параметр next обрабатывается вручную: если гостя перебросило на вход "
  "с закрытой страницы, после входа он возвращается именно туда, а не на "
  "главную. Выход сделан отдельным представлением с декоратором "
  "@require_POST — выход по GET-ссылке позволил бы стороннему сайту "
  "разлогинить пользователя одной картинкой.")
picture(SHOTS / "09-login.png", 13.4)
caption("Рисунок 2 — Страница входа: email вместо логина, пароль скрыт")

# ------------------------------------------------------------------ 6 ------
doc.add_heading("6 Разграничение доступа", level=1)
p("Закрытые страницы защищены декоратором login_required. В настройках "
  "задан LOGIN_URL = \"shop:login\", поэтому неавторизованный посетитель "
  "получает перенаправление на форму входа с параметром next, а не ошибку.")
table(
    ["Страница", "Гость", "Клиент", "Администратор"],
    [
        ["Главная, каталог, карточка букета", "да", "да", "да"],
        ["Корзина, оформление заказа", "да", "да", "да"],
        ["Регистрация, вход", "да", "переход в кабинет", "переход в кабинет"],
        ["Личный кабинет /profile/", "вход", "да", "да"],
        ["Редактирование профиля /profile/edit/", "вход", "да", "да"],
        ["Смена пароля /profile/password/", "вход", "да", "да"],
        ["Мои заказы /orders/", "вход", "только свои", "только свои"],
        ["Административная панель /admin/", "нет", "нет", "да"],
    ],
    [7.0, 3.0, 3.3, 3.2],
    size=10,
)
p("Одной проверки «пользователь вошёл» недостаточно: заказ № 5 принадлежит "
  "конкретному клиенту, и подстановка чужого номера в адресную строку не "
  "должна открывать чужие данные. Поэтому в представлении заказа "
  "дополнительно сравнивается владелец, а для администратора сделано "
  "исключение.")
code('''
def order_detail(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__bouquet"),
                              pk=pk)
    if order.user_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Заказ не найден.")
        return redirect("shop:order_list")
    return render(request, "shop/order_detail.html", {"order": order})
''')
p("Ответ «заказ не найден» выбран намеренно вместо «доступ запрещён»: "
  "он не подтверждает существование чужого заказа. Тот же принцип "
  "применяется и к административной панели — она доступна только при "
  "is_staff, остальные получают перенаправление на форму входа в /admin/.")
picture(SHOTS / "14-admin-users.png", 15.5)
caption("Рисунок 3 — Пользователи в административной панели: клиент и администратор, статус персонала")

# ------------------------------------------------------------------ 7 ------
doc.add_heading("7 Личный кабинет", level=1)
p("Личный кабинет — центральная страница авторизованного клиента. На ней "
  "выводятся ФИО, email, телефон, дата регистрации и последние пять заказов "
  "со статусами, а также кнопки перехода к редактированию данных и смене "
  "пароля.")
picture(SHOTS / "11-profile.png", 15.5)
caption("Рисунок 4 — Личный кабинет клиента со списком последних заказов")
p("Редактирование профиля реализовано через ModelForm по двум полям — "
  "full_name и phone. Email в форму не включён: он является логином, и его "
  "изменение без подтверждения владения почтой сломало бы вход. Дополнительно "
  "проверяется, что в телефоне не меньше десяти цифр — иначе курьеру не "
  "дозвониться.")
code('''
class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("full_name", "phone")

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone and len([c for c in phone if c.isdigit()]) < 10:
            raise ValidationError("Формат: +7 900 000-00-00.")
        return phone
''')
picture(SHOTS / "12-profile-edit.png", 13.4)
caption("Рисунок 5 — Редактирование данных профиля")
p("Смена пароля использует стандартную PasswordChangeForm: старый пароль, "
  "новый пароль и его подтверждение. После сохранения вызывается "
  "update_session_auth_hash() — без него Django сменил бы хэш сессии и "
  "выкинул пользователя на страницу входа сразу после смены пароля.")
code('''
@login_required
def password_change(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Пароль изменён.")
        return redirect("shop:profile")
    return render(request, "shop/password_change.html", {"form": form})
''')
picture(SHOTS / "13-password-change.png", 13.4)
caption("Рисунок 6 — Смена пароля с подсказками валидаторов Django")

# ------------------------------------------------------------------ 8 ------
doc.add_heading("8 Практическая проверка", level=1)
p("Разграничение доступа проверено штатным тестовым клиентом Django: "
  "запросы выполнялись от имени гостя, клиента и администратора. Для проверки "
  "защиты от подмены номера заказа временно создавался второй клиент с "
  "заказом. Ниже приведён реальный вывод.")
code(open("/tmp/users_demo.txt", encoding="utf-8").read())
p("Результаты совпадают с таблицей из раздела 6: гость получает "
  "перенаправление на вход с параметром next, чужой заказ отдаёт "
  "перенаправление в список своих заказов, клиент не проходит в /admin/. "
  "Поле password содержит хэш PBKDF2-SHA256 длиной 89 символов: соль и число "
  "итераций хранятся в самой строке, поэтому проверка пароля не требует "
  "отдельных полей, а смена алгоритма в настройках не ломает старые пароли.")
p("Дополнительно проверено, что после смены пароля вход с новым паролем "
  "работает, а со старым — нет, и что сессия при этом сохраняется: "
  "пользователь остаётся в кабинете и продолжает работу.")

# ------------------------------------------------------------------ 9 ------
doc.add_heading("9 Выводы", level=1)
p("В ходе работы в приложение добавлена полноценная подсистема "
  "пользователей. Реализованы регистрация с проверкой уникальности email, "
  "вход и выход, личный кабинет, редактирование профиля и смена пароля. "
  "Доступ к закрытым страницам ограничен декоратором login_required, "
  "просмотр заказов дополнительно защищён проверкой владельца, а "
  "административные функции отделены флагом is_staff. Пароли хранятся "
  "только в виде хэша PBKDF2-SHA256.")
p("Дальнейшее развитие подсистемы пользователей: подтверждение email при "
  "регистрации, восстановление пароля по почте, привязка гостевых заказов "
  "к аккаунту по номеру телефона, а также журналирование действий "
  "администратора.")

# -------------------------------------------------------------- прилож. ----
page_break()
doc.add_heading("Приложение А. Листинги кода", level=1)
doc.add_heading("А.1 Модель User и менеджер", level=2)
code(open("shop/models.py", encoding="utf-8").read().split("class Bouquet")[0]
     .split("class UserManager")[1].join(["class UserManager", ""]).rstrip())
doc.add_heading("А.2 Формы регистрации и профиля", level=2)
code(open("shop/forms.py", encoding="utf-8").read().split("class CheckoutForm")[0])
doc.add_heading("А.3 Представления пользователя", level=2)
src = open("shop/views.py", encoding="utf-8").read()
start = src.index("def login_view")
end = src.index("# ------------------------------------------------------------ Информация")
code(src[start:end].rstrip())

out = ROOT / "docs" / "Отчёт_задание_4_пользователи_приложения.docx"
doc.save(out)
print("saved:", out, round(out.stat().st_size / 1024), "КБ")
