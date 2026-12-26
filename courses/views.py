from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import Http404
from .models import Course
from .forms import CourseForm
from django.db.models import Avg


# ---------- Помощник: это админ? ----------
def is_admin(user):
    # админ = роль «Администрация» или суперпользователь
    return user.role == 'admin' or user.is_superuser


# ---------- Главная ----------
def home(request):
    # пока просто все курсы, новые сверху
    courses = Course.objects.order_by('-created_at')
    return render(request, 'course/home.html', {'courses': courses})


# ---------- Создать курс ----------
@login_required
def course_create(request):
    # 1. не админ — 404
    if not is_admin(request.user):
        raise Http404
    # 2. нажали «Сохранить»
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('home')
    # 3. просто открыли — пустая форма
    else:
        form = CourseForm()
    return render(request, 'form.html', {'form': form, 'title': 'Новый курс'})


# ---------- Изменить курс ----------
@login_required
def course_update(request, pk):
    # 1. не админ — 404
    if not is_admin(request.user):
        raise Http404
    # 2. находим курс
    course = get_object_or_404(Course, pk=pk)
    # 3. нажали «Сохранить» — меняем ЭТОТ курс
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            return redirect('home')
    # 4. просто открыли — форма со старыми данными
    else:
        form = CourseForm(instance=course)
    return render(request, 'form.html', {'form': form, 'title': 'Изменить курс'})


# ---------- Страница курса ----------
def course_detail(request, pk):
    # 1. находим курс
    course = get_object_or_404(Course, pk=pk)

    # 2. +1 просмотр
    course.views += 1
    course.save()

    # 3. группы курса сразу с преподавателями (без N+1)
    groups = course.groups.select_related('teacher')

    # 4. выпускники: сколько и средний балл
    graduates = course.enrollments.filter(status='finished')
    avg_score = graduates.aggregate(avg=Avg('final_score'))['avg']

    return render(request, 'course/course_detail.html', {
        'course': course,
        'groups': groups,
        'graduates_count': graduates.count(),
        'avg_score': avg_score,
    })


# ---------- Удалить курс ----------
@login_required
def course_delete(request, pk):
    # 1. не админ — 404
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)
    error = ''

    # 2. нажали «Удалить»
    if request.method == 'POST':
        # 3. есть студенты, которые учатся, — нельзя
        if course.enrollments.filter(status='studying').exists():
            error = 'Нельзя удалить: на курсе есть студенты'
        # 4. нет — удаляем
        else:
            course.delete()
            return redirect('home')

    return render(request, 'confirm_delete.html', {'object': course, 'error': error})


# ---------- Открыть / закрыть набор ----------
@login_required
def course_open(request, pk):
    # только админ и только по кнопке (POST)
    if not is_admin(request.user):
        raise Http404
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        # меняем на противоположное: True → False, False → True
        course.is_open = not course.is_open
        course.save()
    return redirect('course-detail', course.pk)