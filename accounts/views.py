from django.shortcuts import render, redirect, get_object_or_404
from .models import EmailCode
from django.core.mail import send_mail
import secrets
from .models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .forms import ProfileForm




def send_code(user,purpose):
    EmailCode.objects.filter(user=user, purpose= purpose)
    code = str(secrets.randbelow(900000) + 100000 )
    EmailCode.objects.create(user=user, code=code, purpose=purpose)
    send_mail(f'Ur code {code}', None, [user.email])


# ---------------------------------------------
def register(request):
    error = ''
    # 1. если нажали «Зарегистрироваться»
    if request.method == 'POST':
        # 2. берём то, что ввёл человек
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        # 3. проверяем по очереди
        if User.objects.filter(username=username).exists():
            error = 'Такой логин уже занят'
        elif User.objects.filter(email__iexact=email).exists():
            error = 'Такая почта уже зарегистрирована'
        elif password != password2:
            error = 'Пароли не совпадают'
        elif len(password) < 8:
            error = 'Пароль должен быть не короче 8 символов'
        elif password.isdigit():
            error = 'Пароль не может быть только из цифр'
        # 4. ошибок нет — создаём пользователя
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_active=False,
            )
            # 5. отправляем код и идём вводить его
            send_code(user, 'verify')
            return redirect('verify-code', user.pk)

    # 6. показываем страницу (пустую или с ошибкой)
    return render(request, 'accounts/register.html', {'error': error})

# ---------------------------------------------------------------------------
def verify_code(request, pk):
    # 1. находим пользователя по номеру из адреса
    user = get_object_or_404(User, pk=pk)
    error = ''

    # 2. если нажали «Подтвердить»
    if request.method == 'POST':
        # 3. берём код, который ввёл человек
        code = request.POST.get('code')
        # 4. ищем такой код у этого пользователя
        found = EmailCode.objects.filter(user=user, purpose='verify', code=code).exists()

        # 5. нашли — включаем аккаунт и входим
        if found:
            user.is_active = True
            user.save()
            login(request, user)
            return redirect('home')
        # 6. не нашли — ошибка
        else:
            error = 'Неверный код'
    return render(request, 'accounts/verify_code.html', {'person': user, 'error': error})
# ----------------------------------------------------------
def resend_code(request, pk):
    # 1. находим пользователя
    user = get_object_or_404(User, pk=pk)
    # 2. отправляем новый код
    send_code(user, 'verify')
    # 3. обратно на страницу ввода кода
    return redirect('verify-code', user.pk)
# -----------------------------------------------


def login_view(request):
    error = ''

    # 1. если нажали «Войти»
    if request.method == 'POST':
        # 2. берём почту/логин и пароль
        login_text = request.POST.get('login')
        password = request.POST.get('password')
        # 3. спрашиваем наш backend: пускать?
        user = authenticate(request, username=login_text, password=password)

        # 4. пустил — входим
        if user:
            login(request, user)
            return redirect('home')
        # 5. не пустил — ошибка
        else:
            error = 'Неверная почта/логин или пароль'

    return render(request, 'accounts/login.html', {'error': error})


# ---------- Выход ----------
def logout_view(request):
    # выходим только по кнопке (POST)
    if request.method == 'POST':
        logout(request)
    return redirect('home')
# --------------------------------------
# ---------- Профиль ----------
@login_required
def profile(request):
    # просто показываем данные того, кто вошёл
    return render(request, 'accounts/profile.html')


# ---------- Редактировать профиль ----------
@login_required
def profile_edit(request):
    # 1. если нажали «Сохранить»
    if request.method == 'POST':
        # 2. форма с введёнными данными и файлом, меняем того, кто вошёл
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        # 3. всё верно (и clean_phone прошёл) — сохраняем
        if form.is_valid():
            form.save()
            return redirect('profile')
    # 4. просто открыли — форма со старыми данными
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'accounts/profile_edit.html', {'form': form})

