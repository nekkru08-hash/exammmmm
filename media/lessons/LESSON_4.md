# Django: Fast Queries and Forms

We continue our project with the custom user. Today we make a **job board**, like hh.uz: companies, and their vacancies.

**You will learn how to:**

- count the queries of a page, see their **SQL**, and fix the **N+1 problem** with `select_related` and `prefetch_related`
- make forms with **Django forms** (`ModelForm`): field types, validation, styling
- do CRUD with forms

---

## Part 1. The `jobs` app


```bash
python manage.py startapp jobs
```

`settings.py`:

```python
INSTALLED_APPS = [
    'accounts',
    'jobs',
    'django.contrib.admin',
    # ...
]
```

`server/urls.py`:

```python
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('jobs.urls')),
    path('auth/', include('accounts.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

Create the folder `templates/jobs`.

> Our `login` and `verify` views do `redirect('home')`. The URL `home` was in `contacts`. We make a new `home` in Part 2. Until then, logging in gives `NoReverseMatch`. This is normal.

### Step 1. `Company` and `Vacancy`

`jobs/models.py`:

```python
from django.conf import settings
from django.db import models
dd

class Company(models.Model):
    name = models.CharField(max_length=100, unique=True)
    city = models.CharField(max_length=50)
    website = models.URLField(blank=True)

    def __str__(self):mcb
        return self.name


class Vacancy(models.Model):
    JOB_TYPES = [
        ('full', 'Full-time'),
        ('part', 'Part-time'),
        ('intern', 'Internship'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='vacancies')
    title = models.CharField(max_length=100)
    job_type = models.CharField(max_length=10, choices=JOB_TYPES, default='full')
    salary = models.IntegerField()
    deadline = models.DateField()
    is_remote = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vacancies')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

We use many field types on purpose. Later each of them becomes a different input in the form.

| Field | Type | Note |
|-------|------|------|
| `company` | `ForeignKey` | one company has many vacancies |
| `title` | `CharField` | short text |
| `job_type` | `CharField` + `choices` | only 3 values are allowed |
| `salary` | `IntegerField` | a number: dollars per month |
| `deadline` | `DateField` | the last day to apply |
| `is_remote` | `BooleanField` | yes / no |
| `description` | `TextField` | long text, not required |
| `website` | `URLField` | a link, it must start with `http://` or `https://` |
| `created_by` | `ForeignKey` to our user | who added the vacancy |

**What are `choices`?** A list of allowed values. Every item has 2 parts:

```python
('intern', 'Internship')
#  ↑           ↑
#  saved in    shown to
#  the database  the user
```

The database saves `'intern'`. To show `'Internship'`, Django gives a method: `vacancy.get_job_type_display()`. In the form, `choices` becomes a `<select>`.

`jobs/admin.py`:

```python
from django.contrib import admin
from .models import Company, Vacancy


admin.site.register(Company)
admin.site.register(Vacancy)
```

```bash
python manage.py makemigrations jobs
python manage.py migrate
```

### Step 2. Demo data

Open the shell:

```bash
python manage.py shell
```

```python
from datetime import date

from accounts.models import User
from jobs.models import Company, Vacancy

me = User.objects.filter(is_superuser=True).first()

tech = Company.objects.create(name='TechNova', city='Tashkent', website='https://technova.uz')
bank = Company.objects.create(name='Silk Road Bank', city='Tashkent')
soft = Company.objects.create(name='Samarkand Soft', city='Samarkand')
cafe = Company.objects.create(name='Coffee Lab', city='Bukhara')

Vacancy.objects.create(company=tech, title='Python developer', salary=1500, deadline=date(2027, 2, 1), is_remote=True, created_by=me)
Vacancy.objects.create(company=tech, title='Django developer', salary=1200, deadline=date(2027, 2, 15), created_by=me)
Vacancy.objects.create(company=tech, title='QA engineer', salary=800, deadline=date(2027, 1, 20), created_by=me)
Vacancy.objects.create(company=tech, title='Python intern', job_type='intern', salary=300, deadline=date(2027, 1, 31), created_by=me)
Vacancy.objects.create(company=bank, title='Backend developer', salary=2000, deadline=date(2027, 3, 1), created_by=me)
Vacancy.objects.create(company=bank, title='Data analyst', salary=1300, deadline=date(2027, 2, 10), created_by=me)
Vacancy.objects.create(company=bank, title='Call center operator', job_type='part', salary=400, deadline=date(2027, 1, 25), created_by=me)
Vacancy.objects.create(company=soft, title='Frontend developer', salary=1000, deadline=date(2027, 2, 20), is_remote=True, created_by=me)
Vacancy.objects.create(company=soft, title='Project manager', salary=1400, deadline=date(2027, 3, 10), created_by=me)
Vacancy.objects.create(company=soft, title='Designer', job_type='part', salary=600, deadline=date(2027, 2, 5), is_remote=True, created_by=me)
```

`Coffee Lab` has no vacancies on purpose.

✅ **Check:** open `/admin/`. There are 4 companies and 10 vacancies.

---

## Part 2. List pages and the N+1 problem

### Step 1. CSS and the base template

Copy `static/css/style.css` from the teacher's project. It is ready, don't write it.

Replace `templates/base.html`:

```html
{% load static %}
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Jobs{% endblock %} · Jobs</title>
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
</head>
<body>
    <header class="topbar">
        <a href="{% url 'home' %}" class="brand">💼 Jobs</a>

        <nav class="nav">
            {% if request.user.is_authenticated %}
                <a href="{% url 'home' %}" class="navlink">Vacancies</a>
                <a href="{% url 'company_list' %}" class="navlink">Companies</a>

                {% if request.user.avatar %}
                    <img src="{{ request.user.avatar.url }}" alt="{{ request.user.username }}" class="avatar">
                {% endif %}
                <span class="navlink">{{ request.user.username }}</span>

                <form method="post" action="{% url 'logout' %}">
                    {% csrf_token %}
                    <button type="submit" class="btn btn--ghost btn--sm">Logout</button>
                </form>
            {% else %}
                <a href="{% url 'login' %}" class="btn btn--ghost btn--sm">Login</a>
                <a href="{% url 'register' %}" class="btn btn--gold btn--sm">Register</a>
            {% endif %}
        </nav>
    </header>

    <main class="page">
        {% block content %}{% endblock content %}
    </main>
</body>
</html>
```

### Step 2. The pages

`jobs/views.py`. First, the simple way, with `.all()`:

```python
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Company, Vacancy


@login_required
def vacancy_list(request):
    vacancies = Vacancy.objects.all().order_by('-created_at')
    return render(request, 'jobs/list.html', {'vacancies': vacancies})


@login_required
def company_list(request):
    companies = Company.objects.all().order_by('name')
    return render(request, 'jobs/companies.html', {'companies': companies})
```

`order_by('-created_at')`: the newest vacancies first.

Create `jobs/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.vacancy_list, name='home'),
    path('companies/', views.company_list, name='company_list'),
]
```

The name is `'home'`, because our `login` and `verify` views do `redirect('home')`.

`templates/jobs/list.html`:

```html
{% extends "base.html" %}

{% block title %}Vacancies{% endblock %}

{% block content %}
<h1 class="page__title">Vacancies</h1>

<table class="table">
    <tr>
        <th>Vacancy</th>
        <th>Company</th>
        <th>Salary</th>
        <th>Deadline</th>
        <th>Added by</th>
        <th></th>
    </tr>
    {% for vacancy in vacancies %}
        <tr>
            <td>
                {{ vacancy.title }}<br>
                <span class="badge">{{ vacancy.get_job_type_display }}</span>
                {% if vacancy.is_remote %}<span class="badge badge--green">Remote</span>{% endif %}
            </td>
            <td>{{ vacancy.company.name }}<br><small class="muted">{{ vacancy.company.city }}</small></td>
            <td>${{ vacancy.salary }}</td>
            <td>{{ vacancy.deadline|date:"d M Y" }}</td>
            <td>{{ vacancy.created_by.username }}</td>
            <td class="table__actions">
            </td>
        </tr>
    {% empty %}
        <tr><td colspan="6" class="muted">No vacancies yet.</td></tr>
    {% endfor %}
</table>
{% endblock %}
```

- `{{ vacancy.get_job_type_display }}`: `Internship`, not `intern`. In templates we write it **without** `()`.
- `vacancy.company.name`: from the vacancy we go to its company. This is a **forward** relation.
- The last column is empty for now. We will put the Edit and Delete links there.

`templates/jobs/companies.html`:

```html
{% extends "base.html" %}

{% block title %}Companies{% endblock %}

{% block content %}
<h1 class="page__title">Companies</h1>

<div class="cards">
    {% for company in companies %}
        <div class="panel">
            <h2 class="panel__title">{{ company.name }}</h2>
            <p class="muted">{{ company.city }} · {{ company.vacancies.all|length }} vacancies</p>
            <ul>
                {% for vacancy in company.vacancies.all %}
                    <li>{{ vacancy.title }} — ${{ vacancy.salary }}</li>
                {% empty %}
                    <li class="muted">No vacancies</li>
                {% endfor %}
            </ul>
        </div>
    {% endfor %}
</div>
{% endblock %}
```

`company.vacancies.all`: from the company we go to all its vacancies. This is a **reverse** relation.

```
Vacancy ──── company ─────► Company         vacancy.company              → one company
Vacancy ◄─── vacancies ──── Company         company.vacancies.all()      → many vacancies
```

We get `vacancies` from `related_name='vacancies'` in the model. Without `related_name`, Django gives the name `vacancy_set`: `company.vacancy_set.all()`.

✅ **Check:** log in, then open `/` and `/companies/`. Both pages work. But are they fast?

### Step 3. How many queries does a page make?

Every time Django asks the database something, it is a **query**. Queries take time. Let's count them.

Change `vacancy_list` for a moment:

```python
from django.db import connection, reset_queries
```

```python
@login_required
def vacancy_list(request):
    reset_queries()

    vacancies = Vacancy.objects.all().order_by('-created_at')
    response = render(request, 'jobs/list.html', {'vacancies': vacancies})

    for query in connection.queries:
        print(query['sql'])
    print('Queries:', len(connection.queries))
    return response
```

| Code | Meaning |
|------|---------|
| `reset_queries()` | start counting from 0 |
| `response = render(...)` | make the page. The `{% for %}` in the template runs here, so the queries happen here |
| `connection.queries` | the list of all queries Django made. It works only with `DEBUG = True` |
| `query['sql']` | the **SQL** of one query: what Django really sent to the database |
| `return response` | send the page, as always |

Open `/` and look at the **terminal**:

```
Queries: 21
```

**21 queries** for 10 vacancies! Look at the SQL above it. Here is a short version: Django writes every column (`"jobs_vacancy"."id", "jobs_vacancy"."title", ...`), we write `*`:

```sql
-- 1. all vacancies
SELECT jobs_vacancy.* FROM jobs_vacancy ORDER BY jobs_vacancy.created_at DESC;

-- 2. the company of the 1st vacancy
SELECT jobs_company.* FROM jobs_company WHERE jobs_company.id = 3 LIMIT 21;
-- 3. the user of the 1st vacancy
SELECT accounts_user.* FROM accounts_user WHERE accounts_user.id = 1 LIMIT 21;

-- 4. the company of the 2nd vacancy: the SAME company again!
SELECT jobs_company.* FROM jobs_company WHERE jobs_company.id = 3 LIMIT 21;
-- 5. the user of the 2nd vacancy: the SAME user again!
SELECT accounts_user.* FROM accounts_user WHERE accounts_user.id = 1 LIMIT 21;

-- ... and so on, 2 queries for every vacancy
```

> `LIMIT 21` is added by Django itself. Don't worry about it.

`Vacancy.objects.all()` takes **only** the vacancies. In the template, `vacancy.company.name` needs the company, so Django goes to the database **again**. And `vacancy.created_by.username` goes again for the user. For every vacancy: 1 + 10 + 10 = 21.

This is the **N+1 problem**: 1 query for the list + N queries in the loop. With 1000 vacancies, it is 2001 queries, and the page becomes slow.

### Step 4. `select_related`: for ForeignKey (one object)

Change one line:

```python
    vacancies = Vacancy.objects.select_related('company', 'created_by').order_by('-created_at')
```

Open `/` again:

```
Queries: 1
```

**1 query!** The SQL in the terminal:

```sql
SELECT jobs_vacancy.*, jobs_company.*, accounts_user.*
FROM jobs_vacancy
INNER JOIN jobs_company  ON jobs_vacancy.company_id    = jobs_company.id
INNER JOIN accounts_user ON jobs_vacancy.created_by_id = accounts_user.id
ORDER BY jobs_vacancy.created_at DESC;
```

**`JOIN`** means: "stick the rows of two tables together". For every vacancy, the database finds the company with `jobs_company.id = jobs_vacancy.company_id`, and the user in the same way. It sends back **one** table with everything:

| vacancy title | company_id | company name | created_by_id | username |
|---------------|------------|--------------|---------------|----------|
| Designer | 3 | Samarkand Soft | 1 | akobir |
| Project manager | 3 | Samarkand Soft | 1 | akobir |
| ... | ... | ... | ... | ... |

Now `vacancy.company` is already inside the vacancy, so Django doesn't ask the database again. The page looks the same, but it is much faster.

### Step 5. `prefetch_related`: for reverse relations (many objects)

Now the companies page. Add the same counter to `company_list`:

```python
@login_required
def company_list(request):
    reset_queries()

    companies = Company.objects.all().order_by('name')
    response = render(request, 'jobs/companies.html', {'companies': companies})

    for query in connection.queries:
        print(query['sql'])
    print('Queries:', len(connection.queries))
    return response
```

Open `/companies/`:

```
Queries: 9
```

We have 4 companies. In the template, every company uses `company.vacancies.all` **two times**: once for `|length`, and once for the `{% for %}`. Every time it is a new query: 1 + 4 × 2 = 9.

The SQL, short:

```sql
-- 1. all companies
SELECT jobs_company.* FROM jobs_company ORDER BY jobs_company.name ASC;

-- 2, 3. the vacancies of Coffee Lab (id 4): for |length, then for {% for %}
SELECT jobs_vacancy.* FROM jobs_vacancy WHERE jobs_vacancy.company_id = 4;
SELECT jobs_vacancy.* FROM jobs_vacancy WHERE jobs_vacancy.company_id = 4;

-- 4, 5. the vacancies of Samarkand Soft (id 3)
SELECT jobs_vacancy.* FROM jobs_vacancy WHERE jobs_vacancy.company_id = 3;
SELECT jobs_vacancy.* FROM jobs_vacancy WHERE jobs_vacancy.company_id = 3;

-- ... and so on for every company
```

`select_related` doesn't work here: a company has **many** vacancies, not one. For this, Django has `prefetch_related`:

```python
    companies = Company.objects.prefetch_related('vacancies').order_by('name')
```

Open `/companies/` again:

```
Queries: 2
```

`prefetch_related` makes **2 queries**. The SQL:

```sql
-- 1. all companies
SELECT jobs_company.* FROM jobs_company ORDER BY jobs_company.name ASC;

-- 2. the vacancies of ALL these companies, in one query
SELECT jobs_vacancy.* FROM jobs_vacancy WHERE jobs_vacancy.company_id IN (4, 3, 2, 1);
```

**`IN (4, 3, 2, 1)`** means: "`company_id` is 4, or 3, or 2, or 1". Django takes the ids from the first query, and asks for all their vacancies **at once**. Then Python puts each vacancy under its company: `company_id = 1` → TechNova, and so on. Now `company.vacancies.all` doesn't go to the database. The vacancies are already there.

> **Why not a `JOIN` here?** One company has **many** vacancies. With a `JOIN`, the database would send TechNova 4 times, once for every vacancy. So `prefetch_related` uses a second, small query instead.

> Why `company.vacancies.all|length`, and not `company.vacancies.count`? `.count` **always** asks the database, even with `prefetch_related`. `|length` counts the vacancies that we already have.

| | `select_related` | `prefetch_related` |
|---|---|---|
| For | **ForeignKey**: `vacancy.company` (one object) | **reverse**: `company.vacancies` (many objects) |
| How | 1 query | 2 queries |
| SQL | `INNER JOIN jobs_company ON ...` | `WHERE company_id IN (4, 3, 2, 1)` |
| Example | `Vacancy.objects.select_related('company')` | `Company.objects.prefetch_related('vacancies')` |
| Our page | 21 → **1** | 9 → **2** |

> **The rule:** if the template goes to another table **inside a `{% for %}`**, use `select_related` or `prefetch_related`.

### Step 6. Remove the counter

The counter was only for learning. Remove `reset_queries()`, the `for` with `print(query['sql'])`, `print('Queries: ...')` and `response`, and the import of `connection`. The views now look like this:

```python
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Company, Vacancy


@login_required
def vacancy_list(request):
    vacancies = Vacancy.objects.select_related('company', 'created_by').order_by('-created_at')
    return render(request, 'jobs/list.html', {'vacancies': vacancies})


@login_required
def company_list(request):
    companies = Company.objects.prefetch_related('vacancies').order_by('name')
    return render(request, 'jobs/companies.html', {'companies': companies})
```

---

## Part 3. Django forms

### What is a Django form?

A **Django form** is a Python class that describes an HTML form. It does **3 jobs** for us:

| Job | Example |
|-----|---------|
| 1. **makes the HTML** | `{{ form }}` → `<input name="title">`, `<select name="company">`, ... |
| 2. **checks the data** (validation) | the salary is a number, the deadline is a date, the title is not empty |
| 3. **gives clean data** | the text `'1500'` becomes the number `1500` |

`ModelForm` has one more job: it **saves** the data to the database.

### Why do we need forms?

Remember our register view: `request.POST.get()` for every field, `if not username: error = ...`, `value="{{ username }}"` in every input. Imagine doing this for a model with 7 fields!

| Without a form (before) | With a Django form |
|---|---|
| we write every `<input>` by hand | `{{ field }}` makes the input |
| `request.POST.get()` for every field | `VacancyForm(request.POST)` takes all of them |
| `if not title: error = ...` by hand | `form.is_valid()` checks everything |
| we check numbers and dates ourselves | Django checks them by the field type |
| `value="{{ title }}"` to keep the data | the form keeps the data by itself |
| `Vacancy.objects.create(title=..., salary=..., ...)` | `form.save()` |

### What is validation?

**Validation** means **checking the data before we use it.**

Everything that comes from the browser is **text**, and it can be anything. The user can send an empty title, `abc` as the salary, or a company that doesn't exist. Somebody can even remove `required` from the HTML in the browser (F12) and send whatever they want. So the **server** must check everything.

We check with one method: `form.is_valid()`. It checks every field, step by step:

```
form.is_valid()
   │
   ├─ 1. Is the field required, and is it empty?          → "This field is required."
   ├─ 2. Is it the right type? (number, date, ...)        → "Enter a whole number."
   ├─ 3. Model rules: max_length, choices, ForeignKey      → "Ensure this value has at most 100 characters"
   └─ 4. Our own rules: clean_salary(), clean_deadline()   → "The salary must be more than 0"
   │
   ├── all good  → True,  and form.cleaned_data has the clean values
   └── problems  → False, and form.errors has the error texts
```

What happens with different data:

| The user sends | `is_valid()` | Result |
|----------------|--------------|--------|
| salary `1500` | ✅ | `cleaned_data['salary']` is `1500`: a **number**, not text |
| deadline `2027-02-01` | ✅ | `cleaned_data['deadline']` is `date(2027, 2, 1)`: a **date** |
| company `1` | ✅ | `cleaned_data['company']` is `<Company: TechNova>`: the **object** |
| salary `abc` | ❌ | Enter a whole number. |
| salary empty | ❌ | This field is required. |
| deadline `tomorrow` | ❌ | Enter a valid date. |
| job type `boss` | ❌ | Select a valid choice. boss is not one of the available choices. |
| company `999` | ❌ | Select a valid choice. That choice is not one of the available choices. |
| title with 150 letters | ❌ | Ensure this value has at most 100 characters (it has 150). |

We didn't write any of these checks! Django knows them from the **field types**. We only write our own rules (Step 4).

> **Important:** use `form.cleaned_data` only **after** `form.is_valid()`. Before it, `cleaned_data` doesn't exist.

### `Form` and `ModelForm`

Django has two kinds of forms.

**1. `forms.Form`** is **not** connected to a model. You write every field yourself:

```python
from django import forms


class FeedbackForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    message = forms.CharField(widget=forms.Textarea)
```

It makes the HTML and checks the data. But it **can't save**: it doesn't know any table. After `is_valid()`, you decide what to do with `cleaned_data`: send an email, search, filter...

**2. `forms.ModelForm`** is made **from a model**:

```python
class VacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = ['title', 'company', 'job_type', 'salary', 'deadline', 'is_remote', 'description']
```

These 4 lines do the same as this long `forms.Form`:

```python
class VacancyForm(forms.Form):
    title = forms.CharField(max_length=100)
    company = forms.ModelChoiceField(queryset=Company.objects.all())
    job_type = forms.ChoiceField(choices=Vacancy.JOB_TYPES)
    salary = forms.IntegerField()
    deadline = forms.DateField()
    is_remote = forms.BooleanField(required=False)
    description = forms.CharField(widget=forms.Textarea, required=False)
```

`ModelForm` **reads the model** and writes these fields for us: the types, `max_length`, `choices`, what is required (`blank=True` → not required). And it adds `form.save()`, which makes a `Vacancy` in the database.

| | `forms.Form` | `forms.ModelForm` |
|---|---|---|
| Fields | you write every field | Django takes them from the model |
| Connected to a model | no | yes: `model = Vacancy` |
| Validation | your fields + `clean_...` | the model rules + `clean_...` |
| `form.save()` | ❌ no | ✅ creates or changes an object |
| Good for | login, search, filters, "send us a message" | create and update (CRUD) |

### Which one do I use?

Ask one question: **does this form create or change a row in a table?**

- **Yes** → `ModelForm`
- **No** → `Form`

| Page | Creates or changes a row? | Form |
|------|---------------------------|------|
| Add a vacancy | yes, a new vacancy | `ModelForm` |
| Edit a vacancy | yes, changes a vacancy | `ModelForm` |
| Edit my profile | yes, changes the user | `ModelForm` |
| Search vacancies | no, only reads | `Form` |
| Login | no, only checks the password | `Form` |
| "Send us a message" | no, only sends an email | `Form` |

Django itself works this way: its ready login form `AuthenticationForm` is a `Form`, and its register form `UserCreationForm` is a `ModelForm`.

Today we make CRUD for vacancies, so we use **`ModelForm`**.

### Step 1. `forms.py`

Create the file `jobs/forms.py`:

```python
from django import forms
from .models import Vacancy


class VacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = ['title', 'company', 'job_type', 'salary', 'deadline', 'is_remote', 'description']
```

- `model = Vacancy`: the form is made from the `Vacancy` model.
- `fields`: which fields are in the form. `created_by` and `created_at` are not here: the user must not choose them.

Each model field becomes a form field with its own HTML input:

| Model field | Form field | HTML |
|-------------|------------|------|
| `CharField` | `CharField` | `<input type="text">` |
| `CharField` + `choices` | `TypedChoiceField` | `<select>` with Full-time, Part-time, Internship |
| `IntegerField` | `IntegerField` | `<input type="number">` |
| `DateField` | `DateField` | `<input type="text">` (we make it `date` later) |
| `BooleanField` | `BooleanField` | `<input type="checkbox">` |
| `TextField` | `CharField` + `Textarea` | `<textarea>` |
| `ForeignKey` | `ModelChoiceField` | `<select>` with all companies |
| `EmailField`, `URLField` | `EmailField`, `URLField` | `<input type="email">`, `<input type="url">` |

### Step 2. The create view

Add to `jobs/views.py`:

```python
from django.shortcuts import get_object_or_404, redirect, render

from .forms import VacancyForm
```

```python
@login_required
def vacancy_create(request):
    form = VacancyForm()

    if request.method == 'POST':
        form = VacancyForm(request.POST)
        if form.is_valid():
            vacancy = form.save(commit=False)
            vacancy.created_by = request.user
            vacancy.save()
            return redirect('home')

    return render(request, 'jobs/form.html', {'form': form})
```

Line by line:

| Code | Meaning |
|------|---------|
| `form = VacancyForm()` | an **empty** form, for GET |
| `VacancyForm(request.POST)` | a form **with the data** the user sent |
| `form.is_valid()` | checks all fields. `True` → good. `False` → the form now has the errors |
| `form.save(commit=False)` | makes a `Vacancy` from the form, but **doesn't save it yet** |
| `vacancy.created_by = request.user` | we fill the field that is not in the form |
| `vacancy.save()` | now save |

If `is_valid()` is `False`, we don't redirect. We go to `render(...)` with the **same form**. It has the user's data and the errors inside it.

> Why `commit=False`? `created_by` is required, but it is not in the form. If we write only `form.save()`, we get `NOT NULL constraint failed: jobs_vacancy.created_by_id`.

URL in `jobs/urls.py`:

```python
path('vacancy-create/', views.vacancy_create, name='vacancy_create'),
```

`templates/jobs/form.html`, the first, simple version:

```html
{% extends "base.html" %}

{% block content %}
<form method="post">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Save</button>
</form>
{% endblock %}
```

`{{ form.as_p }}` shows all fields, each one in a `<p>`, with labels and errors.

✅ **Check:** open `/vacancy-create/` and add a vacancy. It works, but it doesn't look nice. Let's fix it.

### Step 3. Styling the form

**1. Classes for the inputs.** The inputs need our CSS class `input`. We give it with `widgets` in `forms.py`:

```python
class VacancyForm(forms.ModelForm):
    class Meta:
        model = Vacancy
        fields = ['title', 'company', 'job_type', 'salary', 'deadline', 'is_remote', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'input', 'placeholder': 'Python developer'}),
            'company': forms.Select(attrs={'class': 'input'}),
            'job_type': forms.Select(attrs={'class': 'input'}),
            'salary': forms.NumberInput(attrs={'class': 'input', 'placeholder': '1000'}),
            'deadline': forms.DateInput(attrs={'class': 'input', 'type': 'date'}),
            'description': forms.Textarea(attrs={'class': 'input', 'rows': 4}),
        }
        labels = {
            'salary': 'Salary ($ per month)',
            'is_remote': 'Remote work',
        }
```

- A **widget** is the HTML input of a field.
- `attrs={...}` are the HTML attributes. `{'class': 'input'}` becomes `<input class="input">`.
- `'type': 'date'` makes a calendar for the deadline.
- `labels` changes the text of a label. Django makes labels from the field names: `is_remote` → "Is remote". We want "Remote work".

**2. Every field by hand.** Replace `templates/jobs/form.html`:

```html
{% extends "base.html" %}

{% block title %}{% if vacancy %}Edit vacancy{% else %}New vacancy{% endif %}{% endblock %}

{% block content %}
<section class="confirm-wrap">
    <div class="panel auth">
        <h1 class="panel__title">{% if vacancy %}Edit {{ vacancy.title }}{% else %}New vacancy{% endif %}</h1>

        <form method="post" novalidate>
            {% csrf_token %}

            {% for field in form %}
                <div class="field">
                    <span class="field__label">{{ field.label }}</span>
                    {{ field }}
                    {% for error in field.errors %}
                        <span class="field__error">{{ error }}</span>
                    {% endfor %}
                </div>
            {% endfor %}

            <button type="submit" class="btn btn--gold">Save</button>
            <a href="{% url 'home' %}" class="btn btn--ghost">Cancel</a>
        </form>
    </div>
</section>
{% endblock %}
```

| Code | Meaning |
|------|---------|
| `{% for field in form %}` | go through all fields of the form |
| `{{ field.label }}` | the label: "Title", "Company", ... |
| `{{ field }}` | the input itself, with our `class="input"` |
| `field.errors` | the errors of this field |
| `novalidate` | turns off the browser's checks, so we can see **Django's** checks. Remove it when you finish testing |

✅ **Check:** submit the form empty. You see "This field is required." under Title, Company, Salary and Deadline. Write `abc` in Salary: "Enter a whole number." Django checks it because it is an `IntegerField`.

### Step 4. Our own validation

Django checks the field types. But "the salary must be more than 0" and "the deadline can't be in the past" are **our** rules. We write them in methods `clean_<field name>`.

At the top of `jobs/forms.py`:

```python
from datetime import date
```

Add to `VacancyForm`, under `class Meta`:

```python
    def clean_salary(self):
        salary = self.cleaned_data['salary']
        if salary <= 0:
            raise forms.ValidationError('The salary must be more than 0')
        return salary

    def clean_deadline(self):
        deadline = self.cleaned_data['deadline']
        if deadline < date.today():
            raise forms.ValidationError('The deadline can not be in the past')
        return deadline
```

| Code | Meaning |
|------|---------|
| `def clean_salary(self)` | `clean_` + the field name. `is_valid()` calls it by itself |
| `self.cleaned_data['salary']` | the value after Django's own checks. It is already an `int`, not text |
| `raise forms.ValidationError(...)` | the value is bad. The text goes to `field.errors` |
| `return salary` | the value is good. **What you return is saved** |
| `date.today()` | today's date |

`cleaned_data['deadline']` is already a `date`, not text. So we can compare it with `<`.

> ⚠️ Don't forget `return`! Without it, the value becomes `None`.

✅ **Check:** write `-100` as the salary and a date from last year as the deadline. You see both of our errors.

### Step 5. Update

```python
@login_required
def vacancy_update(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk)
    form = VacancyForm(instance=vacancy)

    if request.method == 'POST':
        form = VacancyForm(request.POST, instance=vacancy)
        if form.is_valid():
            form.save()
            return redirect('home')

    return render(request, 'jobs/form.html', {'form': form, 'vacancy': vacancy})
```

It is almost the same as create. The difference is `instance=vacancy`:

| Code | Meaning |
|------|---------|
| `VacancyForm(instance=vacancy)` | a form **filled** with the data of this vacancy |
| `VacancyForm(request.POST, instance=vacancy)` | the new data for **this** vacancy. `save()` changes it and doesn't make a new one |

Here we can write `form.save()` without `commit=False`, because `created_by` already has a value.

We use **the same** `form.html` for create and update. `{% if vacancy %}` changes the title.

### Step 6. Delete

Delete doesn't need a form, so it is the same as before:

```python
@login_required
def vacancy_delete(request, pk):
    vacancy = get_object_or_404(Vacancy, pk=pk)

    if request.method == 'POST':
        vacancy.delete()
        return redirect('home')

    return render(request, 'jobs/delete.html', {'vacancy': vacancy})
```

`templates/jobs/delete.html`:

```html
{% extends "base.html" %}

{% block title %}Delete vacancy{% endblock %}

{% block content %}
<section class="confirm-wrap">
    <div class="panel auth">
        <h1 class="panel__title">Delete {{ vacancy.title }}?</h1>
        <p class="auth__text">{{ vacancy.company.name }}. This can't be undone.</p>

        <form method="post">
            {% csrf_token %}
            <button type="submit" class="btn btn--danger">Yes, delete</button>
            <a href="{% url 'home' %}" class="btn btn--ghost">Cancel</a>
        </form>
    </div>
</section>
{% endblock %}
```

### Step 7. URLs and links

`jobs/urls.py`, the full file:

```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.vacancy_list, name='home'),
    path('companies/', views.company_list, name='company_list'),
    path('vacancy-create/', views.vacancy_create, name='vacancy_create'),
    path('vacancy-update/<int:pk>/', views.vacancy_update, name='vacancy_update'),
    path('vacancy-delete/<int:pk>/', views.vacancy_delete, name='vacancy_delete'),
]
```

In `list.html`, put the links in the empty last column:

```html
<td class="table__actions">
    <a href="{% url 'vacancy_update' vacancy.pk %}">Edit</a>
    <a href="{% url 'vacancy_delete' vacancy.pk %}" class="danger">Delete</a>
</td>
```

In `base.html`, after the Companies link:

```html
<a href="{% url 'vacancy_create' %}" class="btn btn--gold btn--sm">+ Add vacancy</a>
```

✅ **Check:** add, edit and delete a vacancy.

> **Next lesson** we write the same CRUD with **class-based views**. You will see how much shorter it becomes.

---

## Test everything

| # | Do this | Result |
|---|---------|--------|
| 1 | Open `/` without logging in | the login page |
| 2 | Log in and open `/` | the vacancies list. The terminal says `Queries: 1` |
| 3 | Open `/companies/` | every company with its vacancies. Coffee Lab: "No vacancies". The terminal says `Queries: 2` |
| 4 | Click **+ Add vacancy** and submit it empty | "This field is required." |
| 5 | Salary `abc` | "Enter a whole number." |
| 6 | Salary `-100`, deadline last year | both of our errors. The other fields keep their values |
| 7 | Fill it correctly and save | the vacancy is first in the list, "Added by" is you |
| 8 | Click **Edit** | the form is filled, the company and the job type are selected |
| 9 | Change the salary and save | the new salary is in the list, and there is no new vacancy |
| 10 | Click **Delete** → **Yes, delete** | the vacancy is gone |

(Rows 2 and 3 work only while the counter from Part 2 is in the views.)

---

## Common errors

| Error | How to fix it |
|-------|---------------|
| `NoReverseMatch: 'home' not found` after login | `jobs/urls.py` needs `name='home'`, and `server/urls.py` needs `include('jobs.urls')` |
| `No module named 'contacts'` | `'contacts'` is still in `INSTALLED_APPS`, or `include('contacts.urls')` is still in `server/urls.py` |
| `Creating a ModelForm without either the 'fields' attribute or the 'exclude' attribute is prohibited` | Add `fields = [...]` to `class Meta` |
| `NOT NULL constraint failed: jobs_vacancy.created_by_id` | Use `form.save(commit=False)`, then `vacancy.created_by = request.user` and `vacancy.save()` |
| Update makes a **new** vacancy | You forgot `instance=vacancy` in `VacancyForm(request.POST, instance=vacancy)` |
| The update form is empty | You forgot `instance=vacancy` in the GET form |
| `'VacancyForm' object has no attribute 'cleaned_data'` | You used `cleaned_data` before `form.is_valid()` |
| `clean_salary` doesn't work | The name must be `clean_` + the field name, and it must be inside the form class |
| The salary is empty after saving | You forgot `return salary` |
| `name 'date' is not defined` | Add `from datetime import date` at the top of `forms.py` |
| The errors don't appear, the browser shows a popup | That's the browser's check. Add `novalidate` to the `<form>` |
| The inputs have no style | Add `attrs={'class': 'input'}` in `widgets` |
| The list shows `intern`, not `Internship` | Use `{{ vacancy.get_job_type_display }}` |
| The page is slow, many queries | Use `select_related` for ForeignKey, `prefetch_related` for reverse relations |
| `Queries:` is always `0` | `connection.queries` works only with `DEBUG = True` in `settings.py` |

---

## Homework

1. **Company CRUD** with a `CompanyForm` (`ModelForm`): create, update, delete pages.
2. **Validation:** a company name must have at least 3 letters (`clean_name`). The city must start with a capital letter (`clean_city`, use `city[0].isupper()`).
3. **Queries:** on the companies page, show who added each vacancy (`vacancy.created_by.username`) without the N+1 problem. Hint: `prefetch_related('vacancies__created_by')`.

**Extra 1.** Add a search box to the vacancies list with a `forms.Form`: `SearchForm` with one field `q` (`required=False`). Filter the vacancies with `title__icontains`.

**Extra 2.** Make a page for one company: `company/<int:pk>/`. Show the company and all its vacancies with `company.vacancies.all`. Make the company names on `/companies/` links to this page.
