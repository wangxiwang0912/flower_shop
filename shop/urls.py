"""
Маршруты приложения shop.

Каждый маршрут соответствует странице из списка страниц (см. PAGES.md).
"""

from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    # --- Каталог ---
    path("", views.home, name="home"),
    path("catalog/", views.catalog, name="catalog"),
    path("bouquet/<int:pk>/", views.bouquet_detail, name="bouquet_detail"),
    # --- Корзина ---
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:pk>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:pk>/", views.cart_remove, name="cart_remove"),
    # --- Оформление и отслеживание заказов ---
    path("checkout/", views.checkout, name="checkout"),
    path("order/<int:pk>/success/", views.order_success, name="order_success"),
    path("orders/", views.order_list, name="order_list"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    # --- Пользователь ---
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("profile/password/", views.password_change, name="password_change"),
    # --- Информационные страницы ---
    path("about/", views.about, name="about"),
    path("contacts/", views.contacts, name="contacts"),
]