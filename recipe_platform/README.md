# 🍳 Recipe Platform — Django REST Framework Backend

A production-ready social media platform for sharing and rating recipes, built with **Django REST Framework**, **Celery**, and **AWS S3**.

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Environment Variables](#environment-variables)
- [Running the Server](#running-the-server)
- [Running Celery](#running-celery)
- [API Reference](#api-reference)
- [Authentication](#authentication)
- [Throttling & Rate Limiting](#throttling--rate-limiting)
- [Async Tasks](#async-tasks)
- [Scheduled Services](#scheduled-services)
- [Database Optimizations](#database-optimizations)

---

## ✨ Features

| Feature | Details |
|---------|---------|
| **Two user roles** | `customer` (view & rate) and `seller` (create & manage recipes) |
| **Token authentication** | DRF `TokenAuthentication` — one token per user |
| **Rate limiting** | Anonymous: 10 req/min · Authenticated: 100 req/min |
| **Recipe CRUD** | Sellers create/update/delete; all authenticated users view |
| **Recipe ratings** | Customers rate recipes 1–5 stars; one rating per recipe |
| **Average rating** | Computed via DB `annotate` in a single optimized query |
| **Image compression** | Async Celery task resizes images to max 800×800, JPEG quality 70 |
| **Daily emails** | Sent at 6 AM UTC, Mon–Fri only |
| **Weekly S3 export** | All user data exported as CSV to AWS S3 every Monday |

---

## 🛠 Tech Stack

- **Python 3.10+**
- **Django 5.2** + **Django REST Framework 3.15**
- **Celery 5.4** + **Redis** (broker & result backend)
- **django-celery-beat** (periodic task scheduler)
- **Pillow** (image compression)
- **boto3** + **django-storages** (AWS S3)
- **SQLite** (development) / PostgreSQL-ready (production)

---

## 📁 Project Structure

```
recipe_platform/
├── manage.py
├── requirements.txt
├── .env.example              ← Copy to .env and fill values
├── db.sqlite3
├── media/                    ← Uploaded recipe images
│
├── recipe_platform/          ← Django settings package
│   ├── settings.py           ← Full config (auth, DRF, Celery, S3, email)
│   ├── urls.py               ← Root URL config
│   ├── celery.py             ← Celery app definition
│   └── __init__.py           ← Loads Celery on startup
│
├── users/                    ← User management app
│   ├── models.py             ← Custom User (customer / seller)
│   ├── serializers.py        ← Register, Login, Profile serializers
│   ├── views.py              ← Register, Login, Logout, Profile views
│   ├── urls.py
│   ├── admin.py
│   └── tasks.py              ← Daily email + weekly S3 export tasks
│
├── recipes/                  ← Recipe management app
│   ├── models.py             ← Recipe model
│   ├── serializers.py        ← RecipeSerializer with average_rating
│   ├── views.py              ← List/Create + Detail views
│   ├── permissions.py        ← IsSellerPermission
│   ├── urls.py
│   ├── admin.py
│   └── tasks.py              ← compress_recipe_image Celery task
│
└── ratings/                  ← Recipe ratings app
    ├── models.py             ← Rating model (1–5 stars, unique per user/recipe)
    ├── serializers.py        ← RatingSerializer + RatingListSerializer
    ├── views.py              ← Create + List views
    ├── permissions.py        ← IsCustomerPermission
    ├── urls.py
    └── admin.py
```

---

## ⚙️ Setup & Installation

### 1. Activate the virtual environment

```bash
# Windows
.\env\Scripts\activate

# macOS/Linux
source env/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
copy .env.example .env
# Then edit .env with your values
```

### 4. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser (optional, for admin panel)

```bash
python manage.py createsuperuser
```

---

## 🔑 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | *(required)* |
| `DEBUG` | Enable debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `*` |
| `EMAIL_BACKEND` | Django email backend class | Console (dev) |
| `EMAIL_HOST` | SMTP host | `smtp.gmail.com` |
| `EMAIL_PORT` | SMTP port | `587` |
| `EMAIL_USE_TLS` | Use TLS | `True` |
| `EMAIL_HOST_USER` | SMTP username/email | *(empty)* |
| `EMAIL_HOST_PASSWORD` | SMTP password / app password | *(empty)* |
| `CELERY_BROKER_URL` | Redis broker URL | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis result backend | `redis://localhost:6379/0` |
| `AWS_ACCESS_KEY_ID` | AWS access key | *(empty — skips export)* |
| `AWS_SECRET_ACCESS_KEY` | AWS secret key | *(empty)* |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name | *(empty)* |
| `AWS_S3_REGION_NAME` | AWS region | `us-east-1` |

---

## 🚀 Running the Server

```bash
python manage.py runserver
```

The API will be available at: `http://127.0.0.1:8000/`

Admin panel: `http://127.0.0.1:8000/admin/`

---

## 🌿 Running Celery

Celery requires a running **Redis** server.

### Start Redis (if not running)
```bash
# Windows (via WSL or Docker)
docker run -d -p 6379:6379 redis:alpine

# macOS
brew services start redis

# Linux
sudo service redis-server start
```

### Start Celery Worker
```bash
celery -A recipe_platform worker --loglevel=info
```

### Start Celery Beat (Scheduler)
```bash
celery -A recipe_platform beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

### Run both together (development only)
```bash
celery -A recipe_platform worker --beat --loglevel=info
```

---

## 📡 API Reference

### Authentication Endpoints

| Method | URL | Description | Auth Required |
|--------|-----|-------------|---------------|
| `POST` | `/api/users/register/` | Register new user | ❌ No |
| `POST` | `/api/users/login/` | Login & get token | ❌ No |
| `POST` | `/api/users/logout/` | Invalidate token | ✅ Yes |
| `GET` | `/api/users/profile/` | View own profile | ✅ Yes |

### Recipe Endpoints

| Method | URL | Description | Who |
|--------|-----|-------------|-----|
| `GET` | `/api/recipes/` | List all recipes | Any authenticated |
| `POST` | `/api/recipes/` | Create a recipe | Sellers only |
| `GET` | `/api/recipes/<id>/` | Get recipe detail | Any authenticated |
| `PUT/PATCH` | `/api/recipes/<id>/` | Update recipe | Owning seller only |
| `DELETE` | `/api/recipes/<id>/` | Delete recipe | Owning seller only |

**Query parameters for listing:**
- `?search=pasta` — search by name, description, seller username
- `?ordering=average_rating` — sort by any field
- `?page=2` — pagination

### Rating Endpoints

| Method | URL | Description | Who |
|--------|-----|-------------|-----|
| `POST` | `/api/ratings/` | Rate a recipe (1–5) | Customers only |
| `GET` | `/api/ratings/list/?recipe=<id>` | List ratings for a recipe | Any authenticated |

---

## 🔐 Authentication

This API uses **Token Authentication**.

**Include the token in all authenticated requests:**

```
Authorization: Token <your_token_here>
```

**Getting a token:**

```bash
# Register
curl -X POST http://127.0.0.1:8000/api/users/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@example.com", "password": "secret123", "user_type": "customer"}'

# Login
curl -X POST http://127.0.0.1:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "password": "secret123"}'
```

Both responses include a `"token"` field.

---

## ⏱ Throttling & Rate Limiting

| User Type | Rate Limit |
|-----------|-----------|
| Anonymous | 10 requests/minute |
| Authenticated | 100 requests/minute |

When the limit is exceeded, the API returns `HTTP 429 Too Many Requests`.

---

## ⚡ Async Tasks

### Image Compression (`recipes.tasks.compress_recipe_image`)

- **Triggered:** Automatically when a seller uploads a recipe image
- **What it does:** Resizes to max **800×800** pixels (preserving aspect ratio) and re-encodes as **JPEG at quality 70**
- **Retries:** Up to 3 times with 60-second delay on failure

### Manually trigger (for testing):
```python
from recipes.tasks import compress_recipe_image
compress_recipe_image.delay(recipe_id=1)
```

---

## 📅 Scheduled Services

### Daily Email (`users.tasks.send_daily_email`)

- **Schedule:** Every day at **6:00 AM UTC**
- **Skips:** Saturday and Sunday (checked both in cron schedule and task logic)
- **Sends to:** All active users with a valid email address

### Weekly S3 Export (`users.tasks.export_users_to_s3`)

- **Schedule:** Every **Monday at 00:00 UTC**
- **What it does:** Exports all user data (id, username, email, user_type, is_active, date_joined, last_login) as a CSV to `s3://<bucket>/exports/users_YYYY-MM-DD.csv`
- **Skips gracefully** if AWS credentials are not configured (logs a warning instead of crashing)

### Manually trigger (for testing):
```python
from users.tasks import send_daily_email, export_users_to_s3
send_daily_email.delay()
export_users_to_s3.delay()
```

---

## 🗃 Database Optimizations

| Optimization | Where Applied |
|-------------|---------------|
| `select_related('seller')` | All recipe queries — avoids N+1 on seller lookup |
| `select_related('recipe', 'customer')` | Rating queries |
| `annotate(average_rating=Avg(...))` | Recipe list/detail — computes avg in single SQL query |
| `.values_list('email', flat=True)` | Daily email task — fetches only required column |
| `.values(...)` | S3 export task — avoids loading full model instances |
| `DB indexes` | `user_type`, `email`, `recipe.seller`, `recipe.created_at`, `rating.recipe`, `rating.customer` |
| `unique_together` | `(recipe, customer)` on Rating — enforced at DB level |

---

## 🔗 Admin Panel

Access at `http://127.0.0.1:8000/admin/` after creating a superuser.

Registered models:
- **Users** — searchable by username/email, filterable by role
- **Recipes** — searchable by name/seller, filterable by date
- **Ratings** — searchable by recipe/customer, filterable by score
