import re

from django import forms
from django.contrib.auth import get_user_model

from .models import Application, Review

User = get_user_model()


class RegistrationForm(forms.Form):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Минимум 6 символов'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Минимум 8 символов'}),
    )
    full_name = forms.CharField(
        label='ФИО',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Иванов Иван Иванович'}),
    )
    birth_date = forms.DateField(
        label='Дата рождения',
        input_formats=['%d.%m.%Y'],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ДД.ММ.ГГГГ'}),
    )
    phone = forms.CharField(
        label='Телефон',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+7 (___) ___-__-__'}),
    )
    email = forms.EmailField(
        label='E-mail',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'mail@example.com'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if len(username) < 6:
            raise forms.ValidationError('Логин должен содержать минимум шесть символов.')
        if not re.fullmatch(r'[A-Za-z0-9]+', username):
            raise forms.ValidationError('Логин может содержать только латинские буквы и цифры.')
        if not (re.search(r'[A-Za-z]', username) and re.search(r'[0-9]', username)):
            raise forms.ValidationError('Логин должен содержать латинские буквы и цифры.')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Пользователь с таким логином уже существует.')
        return username

    def clean_password(self):
        password = self.cleaned_data['password']
        if len(password) < 8:
            raise forms.ValidationError('Пароль должен содержать минимум восемь символов.')
        return password


class LoginForm(forms.Form):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
    )


class ApplicationForm(forms.ModelForm):
    start_date = forms.DateField(
        label='Дата начала обучения',
        input_formats=['%d.%m.%Y'],
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ДД.ММ.ГГГГ'}),
    )

    class Meta:
        model = Application
        fields = ['transport', 'start_date', 'payment']
        widgets = {
            'transport': forms.Select(attrs={'class': 'form-select'}),
            'payment': forms.Select(attrs={'class': 'form-select'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Ваш отзыв об обучении'}),
        }
