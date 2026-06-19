from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import ApplicationForm, LoginForm, RegistrationForm, ReviewForm
from .models import Application

User = get_user_model()

ADMIN_LOGIN = 'Admin26'
ADMIN_PASSWORD = 'Demo20'
ADMIN_SESSION_KEY = 'is_panel_admin'


def home(request):
    if request.user.is_authenticated:
        return redirect('cabinet')
    return redirect('login')


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = User(
                username=data['username'],
                full_name=data['full_name'],
                birth_date=data['birth_date'],
                phone=data['phone'],
                email=data['email'],
            )
            user.set_password(data['password'])
            user.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно. Добро пожаловать!')
            return redirect('cabinet')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                return redirect('cabinet')
            messages.error(request, 'Неверный логин или пароль.')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def cabinet(request):
    applications = request.user.applications.all()
    return render(request, 'cabinet.html', {
        'applications': applications,
        'review_form': ReviewForm(),
    })


@login_required
def create_application(request):
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Заявка отправлена администратору на согласование.')
            return redirect('cabinet')
    else:
        form = ApplicationForm()
    return render(request, 'application.html', {'form': form})


@login_required
def add_review(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    if not application.is_reviewable or hasattr(application, 'review'):
        messages.error(request, 'Оставить отзыв пока нельзя.')
        return redirect('cabinet')
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.application = application
            review.save()
            messages.success(request, 'Спасибо за ваш отзыв!')
    return redirect('cabinet')


def admin_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            if (form.cleaned_data['username'] == ADMIN_LOGIN
                    and form.cleaned_data['password'] == ADMIN_PASSWORD):
                request.session[ADMIN_SESSION_KEY] = True
                return redirect('admin_panel')
            messages.error(request, 'Неверный логин или пароль администратора.')
    else:
        form = LoginForm()
    return render(request, 'admin_login.html', {'form': form})


def admin_logout(request):
    request.session.pop(ADMIN_SESSION_KEY, None)
    return redirect('admin_login')


def admin_panel(request):
    if not request.session.get(ADMIN_SESSION_KEY):
        return redirect('admin_login')

    applications = Application.objects.select_related('user').all()

    status = request.GET.get('status', '')
    transport = request.GET.get('transport', '')
    sort = request.GET.get('sort', 'new')

    if status:
        applications = applications.filter(status=status)
    if transport:
        applications = applications.filter(transport=transport)
    if sort == 'old':
        applications = applications.order_by('created_at')
    else:
        applications = applications.order_by('-created_at')

    paginator = Paginator(applications, 5)
    page = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    query = params.urlencode()

    return render(request, 'admin_panel.html', {
        'page': page,
        'status': status,
        'transport': transport,
        'sort': sort,
        'query': query,
        'status_choices': Application.STATUS_CHOICES,
        'transport_choices': Application.TRANSPORT_CHOICES,
    })


def change_status(request, pk):
    if not request.session.get(ADMIN_SESSION_KEY):
        return redirect('admin_login')
    application = get_object_or_404(Application, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        valid = {key for key, _ in Application.STATUS_CHOICES}
        if new_status in valid:
            application.status = new_status
            application.save()
            messages.success(request, f'Статус заявки №{application.pk} обновлён.')
    query = request.POST.get('query', '')
    url = reverse('admin_panel')
    return redirect(f'{url}?{query}' if query else url)
