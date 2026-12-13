"""
Представления (прототипы) страниц приложения «Веб-приложение для заказа цветов».

Каждое представление соответствует одной странице из списка страниц (PAGES.md).
Прототипы реализуют минимальную рабочую логику; места, которые на следующих
этапах расширяются (оплата, уведомления, интеграция со складом), помечены TODO.
"""

from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, ProfileForm, RegisterForm
from .models import Bouquet, Order, OrderItem


# ---------------------------------------------------------------- Каталог ----
def home(request):
    """Главная страница: приветствие, хиты каталога, категории."""
    featured = Bouquet.objects.filter(in_stock=True)[:6]
    categories = Bouquet.Category.choices
    return render(
        request,
        "shop/home.html",
        {"featured": featured, "categories": categories},
    )


def catalog(request):
    """Каталог букетов с поиском, фильтром по категории и сортировкой."""
    bouquets = Bouquet.objects.all()

    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "")

    if query:
        bouquets = bouquets.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(composition__icontains=query)
        )
    if category:
        bouquets = bouquets.filter(category=category)

    sort_options = {
        "price_asc": "price",
        "price_desc": "-price",
        "new": "-created_at",
    }
    bouquets = bouquets.order_by(sort_options.get(sort, "-created_at"))

    context = {
        "bouquets": bouquets,
        "categories": Bouquet.Category.choices,
        "query": query,
        "selected_category": category,
        "selected_sort": sort,
        "total_found": bouquets.count(),
    }
    return render(request, "shop/catalog.html", context)


def bouquet_detail(request, pk):
    """Карточка букета: фото, состав, цена, кнопка «В корзину»."""
    bouquet = get_object_or_404(Bouquet, pk=pk)
    similar = Bouquet.objects.filter(
        category=bouquet.category, in_stock=True
    ).exclude(pk=bouquet.pk)[:3]
    return render(
        request, "shop/bouquet_detail.html", {"bouquet": bouquet, "similar": similar}
    )


# ---------------------------------------------------------------- Корзина ---
def cart_detail(request):
    """Страница корзины: список позиций и итоговая сумма."""
    cart = Cart(request)
    return render(
        request, "shop/cart.html", {"cart": cart, "total": cart.get_total_price()}
    )


@require_POST
def cart_add(request, pk):
    """Добавление букета в корзину (только POST, чтобы не менять данные по GET)."""
    cart = Cart(request)
    bouquet = get_object_or_404(Bouquet, pk=pk)
    if not bouquet.in_stock:
        messages.error(request, f"Букет «{bouquet.name}» закончился на складе.")
    else:
        quantity = int(request.POST.get("quantity", 1))
        cart.add(bouquet, quantity=quantity)
        messages.success(request, f"Букет «{bouquet.name}» добавлен в корзину.")
    return HttpResponseRedirect(request.POST.get("next") or reverse("shop:cart_detail"))


@require_POST
def cart_update(request, pk):
    """Изменение количества букета в корзине."""
    cart = Cart(request)
    cart.update(pk, request.POST.get("quantity", 1))
    messages.info(request, "Количество обновлено.")
    return redirect("shop:cart_detail")


@require_POST
def cart_remove(request, pk):
    """Удаление позиции из корзины."""
    Cart(request).remove(pk)
    messages.info(request, "Позиция удалена из корзины.")
    return redirect("shop:cart_detail")


# ------------------------------------------------------------- Оформление ---
def checkout(request):
    """Оформление заказа: контакты, адрес, желаемое время доставки."""
    cart = Cart(request)
    if len(cart) == 0:
        messages.warning(request, "Корзина пуста — сначала выберите букет.")
        return redirect("shop:catalog")

    if request.method == "POST":
        form = CheckoutForm(request.POST, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user if request.user.is_authenticated else None
                order.status = Order.Status.NEW
                order.save()
                for item in cart:
                    OrderItem.objects.create(
                        order=order,
                        bouquet=item["bouquet"],
                        quantity=item["quantity"],
                        unit_price=item["price"],
                    )
                # Итоговая стоимость рассчитывается автоматически
                order.recalculate_total()
                cart.clear()
            # TODO: отправка уведомления флористу и клиенту (email/SMS),
            #       резервирование товара на складе, приём оплаты.
            return redirect("shop:order_success", pk=order.pk)
    else:
        form = CheckoutForm(user=request.user)

    return render(
        request,
        "shop/checkout.html",
        {"form": form, "cart": cart, "total": cart.get_total_price()},
    )


def order_success(request, pk):
    """Страница подтверждения: номер заказа, состав, сумма, время доставки."""
    order = get_object_or_404(Order, pk=pk)
    return render(request, "shop/order_success.html", {"order": order})


@login_required
def order_list(request):
    """История заказов авторизованного клиента."""
    orders = request.user.orders.prefetch_related("items__bouquet")
    return render(request, "shop/order_list.html", {"orders": orders})


@login_required
def order_detail(request, pk):
    """Детали и статус конкретного заказа (отслеживание)."""
    order = get_object_or_404(Order.objects.prefetch_related("items__bouquet"), pk=pk)
    if order.user_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Заказ не найден.")
        return redirect("shop:order_list")
    return render(request, "shop/order_detail.html", {"order": order})


# ------------------------------------------------------------ Пользователь --
def login_view(request):
    """Вход в личный кабинет по email и паролю."""
    if request.user.is_authenticated:
        return redirect("shop:profile")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        auth_login(request, form.get_user())
        messages.success(request, "Вы вошли в личный кабинет.")
        return redirect(request.GET.get("next") or "shop:profile")
    return render(request, "shop/login.html", {"form": form})


@require_POST
def logout_view(request):
    """Выход из аккаунта (POST — защита от выхода по внешней ссылке)."""
    auth_logout(request)
    messages.info(request, "Вы вышли из аккаунта.")
    return redirect("shop:home")


def register(request):
    """Регистрация нового клиента."""
    if request.user.is_authenticated:
        return redirect("shop:profile")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        auth_login(request, user)
        messages.success(request, "Регистрация завершена, добро пожаловать!")
        return redirect("shop:profile")
    return render(request, "shop/register.html", {"form": form})


@login_required
def profile(request):
    """Личный кабинет: данные клиента и краткая история заказов."""
    orders = request.user.orders.all()[:5]
    return render(request, "shop/profile.html", {"orders": orders})


@login_required
def profile_edit(request):
    """Редактирование ФИО и телефона клиента."""
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Данные профиля обновлены.")
        return redirect("shop:profile")
    return render(request, "shop/profile_edit.html", {"form": form})


@login_required
def password_change(request):
    """Смена пароля: старый пароль + новый дважды."""
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        # обновляем хэш в текущей сессии, чтобы пользователя не разлогинило
        update_session_auth_hash(request, user)
        messages.success(request, "Пароль изменён.")
        return redirect("shop:profile")
    return render(request, "shop/password_change.html", {"form": form})


# ------------------------------------------------------------ Информация ----
def about(request):
    """Страница «О нас»: информация о магазине и условиях доставки."""
    return render(request, "shop/about.html")


def contacts(request):
    """Страница «Контакты»: адрес салона, телефон, режим работы."""
    return render(request, "shop/contacts.html")


# --------------------------------------------------------- Ошибки 404/500 ---
def page_not_found(request, exception=None):
    """Страница 404."""
    return render(request, "404.html", status=404)


def server_error(request):
    """Страница 500."""
    return render(request, "500.html", status=500)