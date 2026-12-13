"""Формы приложения: регистрация клиента и оформление заказа."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import Order, User


class RegisterForm(UserCreationForm):
    """Регистрация клиента: email используется как логин."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "full_name", "phone")

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Пользователь с такой почтой уже зарегистрирован.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class CheckoutForm(forms.ModelForm):
    """Форма оформления заказа (адрес и время доставки)."""

    class Meta:
        model = Order
        fields = ("customer_name", "phone", "delivery_address", "delivery_date", "comment")
        widgets = {
            "customer_name": forms.TextInput(attrs={"placeholder": "Иванова Анна"}),
            "phone": forms.TextInput(attrs={"placeholder": "+7 900 000-00-00"}),
            "delivery_address": forms.TextInput(
                attrs={"placeholder": "г. Москва, ул. Тверская, д. 1, кв. 10"}
            ),
            "delivery_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "comment": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Текст открытки, пожелания курьеру"}
            ),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["delivery_date"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"]
        self.fields["comment"].required = False
        if user is not None and user.is_authenticated:
            self.fields["customer_name"].initial = user.full_name
            self.fields["phone"].initial = user.phone

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise ValidationError("Укажите номер телефона в формате +7 900 000-00-00.")
        return phone

class ProfileForm(forms.ModelForm):
    """Редактирование данных клиента в личном кабинете."""

    class Meta:
        model = User
        fields = ("full_name", "phone")
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Иванова Анна Сергеевна"}),
            "phone": forms.TextInput(attrs={"placeholder": "+7 900 000-00-00"}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone:
            digits = "".join(ch for ch in phone if ch.isdigit())
            if len(digits) < 10:
                raise ValidationError("Укажите номер в формате +7 900 000-00-00.")
        return phone
