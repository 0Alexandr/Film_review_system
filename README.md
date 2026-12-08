# КиноОтзыв

КиноОтзыв - Python-проект для хранения фильмов, пользователей, оценок и текстовых отзывов.

## Используемые технологии

Python 3, Django 5.2, Django Template Language (DTL), HTML5, CSS3,
JavaScript, Bootstrap 5.3, SQLite и модуль `sqlite3`, SQL, JSON (исходные
данные), Git, pytest, flake8.

## Веб-интерфейс (Django)

Django-проект `filmreviews` и три приложения:

| Приложение | URL | Имя маршрута | Шаблон |
|---|---|---|---|
| `homepage` | `/` | `homepage:index` | `homepage/index.html` |
| `catalog` | `/movies/` | `catalog:list` | `catalog/movie_list.html` |
| `catalog` | `/movies/search/` | `catalog:search` | `catalog/movie_search.html` |
| `catalog` | `/movies/<int:movie_id>/` | `catalog:detail` | `catalog/movie_detail.html` |
| `reviews` | `/reviews/` | `reviews:list` | `reviews/review_list.html` |
| `reviews` | `/reviews/statistics/` | `reviews:statistics` | `reviews/statistics.html` |
| `reviews` | `/reviews/<int:review_id>/` | `reviews:detail` | `reviews/review_detail.html` |

Страницы формируются Django-шаблонами. Представления выполняют SQL-запросы
к базе SQLite, передают результат в словарь `context` и вызывают `render()`.

Для несуществующих фильма или отзыва шаблон показывает сообщение
«не найден» через `{% if %}`, а `render()` возвращает статус `404`.
Для неизвестных адресов подключен `handler404` с шаблоном `templates/404.html`
(виден при `DEBUG = False`).

## Django Template Language

- **Базовый шаблон** `templates/base.html`: `<head>`, Bootstrap, собственный
  CSS, навигация, контейнер страницы, подвал, подключение JavaScript.
  Блоки `{% block title %}` и `{% block content %}` переопределяются
  дочерними шаблонами через `{% extends "base.html" %}`.
- **Включаемые шаблоны** (`{% include %}`):
  - `templates/includes/navigation.html` – меню сайта;
  - `catalog/includes/movie_card.html` – карточка фильма;
  - `reviews/includes/review_verdict.html` – вердикт отзыва
    («Рекомендует» / «Не рекомендует»), используется на трех страницах.
- **Контекст**: например, `{"movies": ...}` в `movie_list()` и
  `{% for movie in movies %}` в шаблоне.
- **Циклы и условия**: `{% for %}` с `{% empty %}` для пустых списков,
  `{% if review.recommended %}`, `{% if movie.reviews_count %}`, `{% if movie %}`.
- **Фильтры**: `length` (количество фильмов и отзывов), `default`
  (режиссёр, имя автора, текст отзыва), `truncatechars:40` (краткий текст
  в таблице), `floatformat:1` (средняя оценка). Дата отзыва форматируется
  в SQL функцией `strftime('%d.%m.%Y', ...)`.

## URL-маршрутизация

В каждом `urls.py` приложения задан `app_name`, поэтому маршруты имеют вид
`homepage:index`, `catalog:list`, `catalog:search`, `catalog:detail`,
`reviews:list`, `reviews:statistics`, `reviews:detail`. Ссылки в шаблонах строятся тегом `{% url %}`, например
`{% url 'catalog:detail' movie.id %}`, жестко заданных адресов нет.

## Статические файлы

Каталог `homepage/static/homepage/`:

- `css/style.css` – собственное оформление: карточки статистики и фильмов,
  рейтинг, вердикт отзыва, цитата отзыва, логотип, подвал;
- `js/main.js` – выводит текущий год в подвале и подсвечивает пункт меню
  текущего раздела;
- `img/logo.svg` – логотип в навигации.

Подключение: `{% load static %}` и `{% static 'homepage/css/style.css' %}`.
Проверка: `python manage.py findstatic homepage/img/logo.svg`.

## База данных SQLite (ПР7)

На ПР7 данные проекта перенесены из JSON в базу SQLite `data/filmreviews.sqlite`.
Веб-приложение использует Django ORM для работы с таблицами ПР7; консольный
слой и скрипты импорта продолжают использовать `sqlite3`.

### Структура базы

| Таблица | Поле | Тип | Ограничения |
|---|---|---|---|
| `movies` | `id` | INTEGER | PRIMARY KEY |
| | `title` | TEXT | NOT NULL |
| | `year` | INTEGER | NOT NULL |
| | `genre` | TEXT | NOT NULL |
| | `director` | TEXT | может быть NULL |
| `users` | `id` | INTEGER | PRIMARY KEY |
| | `name` | TEXT | NOT NULL |
| | `registration_date` | TEXT | NOT NULL, `YYYY-MM-DD` |
| `reviews` | `id` | INTEGER | PRIMARY KEY |
| | `movie_id` | INTEGER | NOT NULL, FOREIGN KEY → `movies.id` |
| | `user_id` | INTEGER | NOT NULL, FOREIGN KEY → `users.id` |
| | `rating` | INTEGER | NOT NULL, CHECK 1–10 |
| | `text` | TEXT | может быть NULL (оценка без текста) |
| | `publication_date` | TEXT | NOT NULL, `YYYY-MM-DD` |
| | `recommended` | INTEGER | NOT NULL, 0/1, DEFAULT 1 |

Связи: один фильм – много отзывов, один пользователь – много отзывов.

### Файлы слоя базы данных

- `sql/schema.sql` – команды `CREATE TABLE IF NOT EXISTS` с первичными и
  внешними ключами;
- `sql/queries.sql` – 18 проверенных SQL-запросов с комментариями: списки,
  `WHERE` (`=`, `BETWEEN`, `LIKE`, `IS NULL`), `JOIN`, `LEFT JOIN`,
  `COUNT/AVG/MIN/MAX/SUM`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT/OFFSET`;
- `db/database.py` – `get_connection()` (`PRAGMA foreign_keys = ON`,
  `row_factory = sqlite3.Row`), `fetch_all()` и `fetch_one()`;
- `db/import_json.py` – перенос данных из JSON: создаёт схему, очищает таблицы,
  вставляет записи `executemany()` в порядке `movies` → `users` → `reviews`,
  при ошибке выполняет `rollback()`;
- `db/run_queries.py` – выполняет все запросы из `queries.sql` и печатает
  результаты (проверка запросов без отдельного SQLite CLI).

Создание базы и проверка запросов:

```bash
python -m db.import_json
python -m db.run_queries
```

### Страницы, получающие данные из SQLite

| Страница | Что выполняется в SQL |
|---|---|
| `/` | `COUNT`, `AVG`, лучшие фильмы (`JOIN` + `GROUP BY` + `LIMIT ?`), последние отзывы (`JOIN` + `ORDER BY` + `LIMIT ?`) |
| `/movies/` | рейтинг фильмов: `LEFT JOIN` + `COUNT` + `AVG` + `GROUP BY` |
| `/movies/<id>/` | фильм `WHERE movies.id = ?`, отзывы фильма `JOIN users` |
| `/movies/search/` | поиск по жанру, части названия (`LIKE`) и минимальной оценке (`HAVING`) |
| `/reviews/` | отзывы `JOIN movies JOIN users`, фильтр по вердикту `WHERE` |
| `/reviews/<id>/` | один отзыв `WHERE reviews.id = ?` |
| `/reviews/statistics/` | итоги `COUNT/AVG/MIN/MAX/SUM`, `GROUP BY` по жанрам и пользователям, фильмы с порогом отзывов `HAVING COUNT(...) >= ?` |

Все значения от пользователя (id, жанр, строка поиска, пороги) передаются
в запросы параметрами `?`; конкатенация и f-строки для подстановки значений
не используются.

JSON-файлы `data/*.json` сохранены: это исходные данные для импорта и данные
консольной версии `main.py` (классы `models/`, модуль `storage.py`).
Формы Django не используются. Сведения о внедрении ORM в веб-представлениях
приведены в разделе «Django ORM (ПР9)» ниже.

## Запуск Django-проекта

```bash
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m db.import_json
python manage.py check
python manage.py test
python manage.py runserver
```

После запуска откройте:

- `http://127.0.0.1:8000/`;
- `http://127.0.0.1:8000/movies/`;
- `http://127.0.0.1:8000/movies/1/`;
- `http://127.0.0.1:8000/movies/search/`;
- `http://127.0.0.1:8000/reviews/`;
- `http://127.0.0.1:8000/reviews/1/`;
- `http://127.0.0.1:8000/reviews/statistics/`;
- `http://127.0.0.1:8000/movies/999/`.

## Что реализовано

- коллекции объектов фильмов, пользователей и отзывов;
- поиск фильмов по названию, жанру и режиссеру;
- фильтрация фильмов по жанру;
- сортировка и вывод лучших фильмов по среднему рейтингу;
- статистика по жанрам и рейтингам;
- добавление фильмов, пользователей и отзывов;
- проверка корректности оценки от 1 до 10;
- загрузка и сохранение данных в JSON;
- автоматические тесты pytest.

## Объектная модель

### `Movie`

Фильм в каталоге.

Атрибуты: `movie_id`, `title`, `year`, `genre`, `director`, `reviews`.

Методы и свойства:

- `average_rating` - средняя оценка фильма;
- `add_review()` - добавляет отзыв к фильму;
- `latest_review()` - возвращает последний отзыв;
- `has_genre()` - проверяет жанр;
- `to_dict()` и `from_dict()` - преобразование для JSON;
- `__str__()` - строковое представление фильма.

### `User`

Пользователь системы.

Атрибуты: `user_id`, `name`, `registration_date`.

Методы: `to_dict()`, `from_dict()`, `__str__()`.

### `Review`

Отзыв пользователя на фильм.

Атрибуты: `review_id`, `movie_id`, `user_id`, `rating`, `text`, `publication_date`, `recommended`.

Методы и свойства:

- `rating` - свойство с проверкой значения от 1 до 10;
- `is_positive()` - проверяет, является ли отзыв положительным;
- `to_dict()` и `from_dict()` - преобразование для JSON;
- `__str__()` - строковое представление отзыва.

### `FilmReviewSystem`

Класс, который организует взаимодействие объектов.

Методы:

- `add_movie()` - добавляет фильм;
- `add_user()` - добавляет пользователя;
- `add_review()` - создает отзыв и связывает его с фильмом и пользователем;
- `get_movie()` и `get_user()` - поиск объектов по идентификатору.

## Структура проекта

```text
Film_review_system/
├── data/
│   ├── filmreviews.sqlite
│   ├── movies.json
│   ├── reviews.json
│   └── users.json
├── db/
│   ├── __init__.py
│   ├── database.py
│   ├── import_json.py
│   ├── run_queries.py
│   └── testing.py
├── sql/
│   ├── queries.sql
│   └── schema.sql
├── filmreviews/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── templates/
│   ├── includes/
│   │   └── navigation.html
│   ├── 404.html
│   └── base.html
├── homepage/
│   ├── static/homepage/
│   │   ├── css/style.css
│   │   ├── img/logo.svg
│   │   └── js/main.js
│   ├── templates/homepage/index.html
│   ├── urls.py
│   └── views.py
├── catalog/
│   ├── templates/catalog/
│   │   ├── includes/movie_card.html
│   │   ├── movie_detail.html
│   │   ├── movie_list.html
│   │   └── movie_search.html
│   ├── urls.py
│   └── views.py
├── reviews/
│   ├── templates/reviews/
│   │   ├── includes/review_verdict.html
│   │   ├── review_detail.html
│   │   ├── review_list.html
│   │   └── statistics.html
│   ├── urls.py
│   └── views.py
├── tests/
│   ├── test_database.py
│   ├── test_models.py
│   ├── test_services.py
│   └── test_storage.py
├── main.py
├── manage.py
├── models/
├── services.py
├── storage.py
├── requirements.txt
└── README.md
```

## JSON-данные

Данные хранятся в трех файлах:

- `data/movies.json` - фильмы;
- `data/users.json` - пользователи;
- `data/reviews.json` - отзывы.

В JSON сохраняются обычные словари и списки. При запуске они преобразуются в объекты `Movie`, `User` и `Review`, а при сохранении объекты снова переводятся в JSON-структуры.

## Создание виртуального окружения

```bash
py -m venv venv
```

## Активация окружения

```bash
.\venv\Scripts\Activate.ps1
```

## Установи зависимости

```bash
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Запуск проекта

```bash
.\venv\Scripts\python.exe main.py
```

Если файлы данных пустые или отсутствуют, программа создаст демонстрационные данные.

## Тесты

Запуск тестов:

```bash
.\venv\Scripts\python.exe -m pytest -v
.\venv\Scripts\python.exe manage.py test
```

`tests/test_database.py` проверяет схему, внешние ключи, ограничение
`CHECK`, полноту импорта из JSON и выполнение всех запросов из
`sql/queries.sql`. Django-тесты (`tests.py` приложений) работают на
временной копии базы, созданной из JSON (`db/testing.py`).

Проверка стиля:

```bash
.\venv\Scripts\python.exe -m flake8 .
```

## Дальнейшее развитие

Формы Django для создания и редактирования фильмов и отзывов описаны в разделе
«Формы Django (ПР11)».
# Django ORM (ПР9)

Веб-представления проекта работают через Django ORM. Модели находятся в `catalog.models` (`Movie`) и `reviews.models` (`User`, `Review`). Модели используют существующие таблицы `movies`, `users`, `reviews` посредством `Meta.db_table`; база указана как `data/filmreviews.sqlite`. Идентификаторы и связи исходных данных сохранены.

Начальные миграции созданы командами:

```powershell
python manage.py makemigrations catalog reviews
python manage.py migrate --fake-initial
```

`--fake-initial` нужен потому, что таблицы моделей были созданы ранее в ПР7. Django регистрирует состояние миграций, распознавая уже существующие таблицы. Представления каталога, отзывов и главной страницы используют ORM-фильтрацию, сортировку, аннотации, агрегаты и загрузку связанных объектов. Модуль `db/` сохранен для консольной части и прежнего механизма импорта; Django-представления к нему больше не обращаются.

Проверка конфигурации: `python manage.py check`.

# Django Admin и дополнительные возможности ORM (ПР10)

Административная панель доступна по адресу `/admin/`. В ней зарегистрированы
модели `Movie`, `User` и `Review` с русскоязычными наименованиями, поиском,
фильтрами и сортировкой. На страницах фильма и пользователя доступны
встроенные списки связанных отзывов. Для `Movie` добавлены уникальный `slug`,
`get_absolute_url()` и сохраняемое вычисляемое поле `title_length`.

Маршрут карточки фильма по slug имеет вид `/movies/slug/<slug>/`. Исторические
фильмы получили slug вида `интерстеллар-1` миграцией `catalog.0002`.

Общий контекст шаблонов содержит `site_name` и `movies_count`; отладочная
панель доступна в режиме `DEBUG` по маршруту `/__debug__/`.

После установки зависимостей создайте учётную запись администратора вручную:

```powershell
python manage.py createsuperuser
```

Проверка ПР10:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
python -m pytest -q
python -m flake8 .
```

# Формы Django (ПР11)

Фильтр отзывов — класс `ReviewFilterForm` (`forms.Form`): фильм, автор, вердикт,
дата и сортировка приходят через GET и применяются только после `is_valid()`.
Создание и изменение отзыва — `ReviewForm` (`ModelForm`). В форме нет поля
`status`: новый отзыв публикуется, а отмена отдельным POST-запросом вызывает
`Review.cancel()` и ставит статус «Отменён». Отменённый отзыв остаётся в базе,
не попадает в `Review.objects.active()` и не мешает тому же автору снова
написать отзыв на этот фильм. Дата публикации не может быть прошедшей;
при редактировании уже сохранённая дата не считается ошибкой. Повторный
опубликованный отзыв того же автора на тот же фильм отклоняется, а текущая
запись при редактировании исключается через `exclude(pk=...)`.

Постер фильма — `ImageField` `Movie.poster`. Форма `MovieForm` принимает файл
(`request.FILES`, `enctype="multipart/form-data"`), файлы лежат в `media/`,
адрес задаётся `MEDIA_URL`. Все POST-формы содержат `{% csrf_token %}`.
Отмена отзыва методом GET возвращает 405.

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
python -m pytest -q
python -m flake8 .
```

# Классовые представления (ПР13)

Главная страница — `HomePageView` (`TemplateView`): шаблон `homepage/index.html`,
статистика, три лучших фильма и последние отзывы собираются в `get_context_data()`.

Список отзывов — `ReviewListView` (`DataMixin`, `ListView`). Выборка активных
отзывов, фильтр и сортировка — в `get_queryset()`. На странице 5 записей
(`paginate_by` задаёт примесь). Пустой результат не даёт 404: `allow_empty = True`.
Переход между страницами использует `{% querystring %}`, поэтому фильтр и
сортировка остаются в адресе. Заголовок и описание страницы приходят из примеси,
общее число отзывов по фильтру — из `get_context_data()` (`total_reviews`).

Карточка отзыва — `ReviewDetailView` (`DetailView`), параметр URL `review_id`.
Карточка фильма — `MovieDetailView`: тот же класс открывает фильм по номеру и по
`slug`. Заголовки вкладок «Отзыв № N» и «Фильм: название» собирает `DataMixin`.

Создание и изменение отзыва — `ReviewCreateView` и `ReviewUpdateView`. Форма
`ReviewForm` проверяет дату и запрет второго опубликованного отзыва того же
автора на тот же фильм. С ПР14 автор назначается на сервере, поле автора из
формы убрано. Отмена отзыва — `@login_required` и `@require_POST`.

Примесь `DataMixin` лежит в `filmreviews/utils.py`: `title_page`, `paginate_by`,
`extra_context` и `get_mixin_context()`. В списке наследования она стоит первой.

```powershell
python manage.py check
python manage.py test
python -m pytest -q
python -m flake8 .
```

# Пользователи Django (ПР14)

Учётные записи — модель `users.User` (`AbstractUser`). Настройка
`AUTH_USER_MODEL = "users.User"`. У отзыва поле автора ссылается на
`settings.AUTH_USER_MODEL`. Дополнительное поле `name` показывается в навигации.

Регистрация — `CustomUserCreationForm` и `RegisterView`. После неё открывается
страница `users:register_done`. Вход и выход — `LoginView` и `LogoutView`.
Выход отправляется POST-запросом. Смена пароля и восстановление используют
встроенные представления Django. Письма сохраняются в каталог `sent_emails`
(`filebased.EmailBackend`). Профиль редактирует имя и почту, логин в форму не входит.

Список, карточка, создание, изменение и отмена отзыва доступны только
вошедшему пользователю и только для его отзывов. Владелец нового отзыва
назначается на сервере: `form.instance.user = self.request.user`. Чужой отзыв
по прямому адресу даёт 404. Каталог фильмов и статистика остаются открытыми.
Фильтр по автору из списка убран. Группа «Менеджеры отзывов» получает права
просмотра, изменения и `reviews.cancel_review`. У участника группы в навигации
виден значок «Менеджер».

Демонстрационные учётные записи после переноса данных: логин `user1`, `user2`,
`user3`, пароль `Film-review-17`. `user1` входит в группу менеджеров.

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest -v
python -m flake8 .
```

# Автоматизированные тесты (ПР15)

Тесты Django запускаются pytest и плагином pytest-django. Настройки лежат в
`pytest.ini`: модуль `filmreviews.settings`, поиск файлов `test_*.py`, подробный
вывод `-v`. Общие фикстуры — в корневом `conftest.py`: пользователи, фильм,
опубликованный и отменённый отзывы, отзыв другого автора и авторизованный клиент.

Каталоги `tests/` есть в `homepage`, `catalog`, `reviews` и `users`. Проверки
разложены по моделям, менеджеру `Review.objects.active()`, формам, маршрутам и
представлениям. Старые файлы `tests.py` на unittest убраны, чтобы не смешиваться
с пакетом `tests`.

Предметные правила КиноОтзыва: оценка от 1 до 10, нельзя опубликовать отзыв
прошедшей датой, у автора только один опубликованный отзыв на фильм, отменённый
отзыв место не занимает. Чужой отзыв по прямому адресу даёт 404, без входа
список отзывов перенаправляет на `/users/login/`. Отмена выполняется только
методом POST.

```powershell
python -m pytest --collect-only
python -m pytest reviews/tests/test_forms.py
python -m pytest -v
```
