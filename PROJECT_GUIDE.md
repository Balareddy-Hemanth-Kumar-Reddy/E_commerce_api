# E-Commerce API — Beginner's Complete Guide

> **Audience:** Fresher / beginner who knows basic programming but nothing about Django.  
> **Goal:** Understand every part of this project so you can explain it to anyone — no other resource needed.

---

## Table of Contents

1. [Big Picture](#1-big-picture)
2. [Django Basics Using This Repo](#2-django-basics-using-this-repo)
3. [Folder Tour](#3-folder-tour)
4. [Every Change (Git History)](#4-every-change-git-history)
5. [Run Locally](#5-run-locally)
6. [Testing](#6-testing)
7. [Glossary](#7-glossary)
8. [Self-Check](#8-self-check)

---

## 1. Big Picture

This project is a **Django REST API for an e-commerce shop**. It lets users register, log in (with JWT tokens), browse products, add products to a cart, update cart items, and check out to create an order. When checkout happens, stock is reduced and the cart is cleared.

### Parts of the project

```mermaid
graph TD
    Client[Mobile App / Website / Postman] -->|HTTP request| URLS[Django URLs]
    URLS -->|routes to| VIEWS[Django Views]
    VIEWS -->|reads/writes| MODELS[Django Models / Database]
    MODELS -->|returns data| SERIALIZERS[Serializers convert to JSON]
    SERIALIZERS -->|JSON response| VIEWS
    VIEWS -->|HTTP response| Client
    AUTH[JWT Authentication] -.->|protects| VIEWS
```

| Part | What it does | Real-life example |
|------|-------------|-------------------|
| Client | Sends requests (browser, phone app, Postman) | You typing `amazon.com` in a browser |
| Django URLs | Maps web addresses to code functions | A sign above a shop door telling you where the checkout counter is |
| Django Views | Contains the logic (what to do for each request) | The shop assistant who takes your order |
| Django Models | Defines database tables | A ledger book where product prices are written |
| Serializers | Turns database rows into JSON (and back) | A translator converting a handwritten note into a text message |
| JWT Authentication | Checks if the user is logged in | A security guard checking your ID card |

> **One-line summary:** This is a Django + Django REST Framework + Simple JWT project that runs a product catalog, shopping cart, and checkout system over HTTP.


## 2. Django Basics Using This Repo

### 2.1 Project vs Apps

| Term | Meaning in this repo | Real-life example |
|------|---------------------|-------------------|
| **Project** | The whole website. Folder `config/`. Holds settings, root URLs, WSGI/ASGI. | A shopping mall building |
| **App** | One feature of the website. Folder `api/`. Holds models, views, serializers, URLs. | One shop inside the mall |

In Django, one project can contain many apps. Here we have one project called `config` and one app called `api`.

**File links:**
- Project settings: `config/settings.py`
- App config: `api/apps.py#L4` (`class ApiConfig`)

```python
# api/apps.py#L4-L5
class ApiConfig():
    name = 'api'
```

`name = 'api'` tells Django: "this app is called `api`."

### 2.2 One Real Request Traced Step by Step

Let's trace a **GET request to `api/products/`** (list all products).

#### Step 1 — The URL arrives
The browser sends `GET http://localhost:8000/api/products/`.

Django's root URL config is `config/urls.py`. It sees the path starts with `api/` and hands it to `api/urls.py`.

```python
# config/urls.py#L24-L39
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    ...
]
```

`include("api.urls")` means: "look in `api/urls.py` for the rest of the address."

#### Step 2 — App URLs match the view
In `api/urls.py`, the path `products/` matches the `products` view function.

```python
# api/urls.py#L26-L30
path(
    "products/",
    products,
    name="products"
),
```

#### Step 3 — The view runs
`products` is a function in `api/views.py`. It is decorated with `@api_view(["GET", "POST"])`, so it only accepts GET and POST.

```python
# api/views.py#L69-L81
@api_view(["GET", "POST"])
def products(request):

    if request.method == "GET":

        products = Product.objects.all()

        serializer = ProductSerializer(
            products,
            many=True
        )

        return Response(serializer.data)
```

`Product.objects.all()` asks the database for every product row.

#### Step 4 — The model
`Product` is defined in `api/models.py`. It maps to a database table.

```python
# api/models.py#L5-L18
class Product(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )
    stock = models.PositiveIntegerField()
    created_at = models.DateTimeField(
        auto_now_add=True
    )
```

`models.Model` — a Django class that turns this Python class into a database table. One row = one product.

#### Step 5 — The serializer turns data into JSON
`ProductSerializer` converts the database rows into JSON that the browser can read.

```python
# api/serializers.py#L17-L21
class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = "__all__"
```

`serializers.ModelSerializer` — a shortcut that automatically creates serializer fields from model fields. `fields = "__all__"` means "send every column."

#### Step 6 — Response goes back
`Response(serializer.data)` sends JSON back to the browser:

```json
[
  {"id": 1, "name": "T-Shirt", "description": "Cotton tee", "price": "19.99", "stock": 50, "created_at": "2026-01-01T10:00:00Z"}
]
```

> **One-line summary:** A request travels: `urls.py` → `views.py` → `models.py` (database) → `serializers.py` (JSON) → back to the browser.
## 3. Folder Tour

```
ecommerce_api/
├── .env                  # Environment variables (empty right now — see Warning)
├── db.sqlite3            # The database file (SQLite)
├── manage.py             # Django command-line tool
├── PROJECT_GUIDE.md      # This file
├── config/               # The Django PROJECT (settings, root URLs)
│   ├── __init__.py
│   ├── asgi.py           # Entry point for async web servers
│   ├── settings.py       # All project settings (apps, DB, auth, etc.)
│   ├── urls.py           # Root URL dispatcher
│   └── wsgi.py           # Entry point for sync web servers
├── api/                  # The Django APP (e-commerce logic)
│   ├── __init__.py
│   ├── admin.py          # Django admin registration (empty — models not shown in admin yet)
│   ├── apps.py           # App configuration
│   ├── models.py         # Database tables: Product, Cart, CartItem, Order, OrderItem
│   ├── serializers.py    # JSON converters for each model
│   ├── tests.py          # Tests (currently just boilerplate)
│   ├── urls.py           # App-level URLs
│   ├── views.py          # Request handlers (register, products, cart, checkout...)
│   └── migrations/       # Database change history files
│       ├── __init__.py
│       ├── 0001_initial.py
│       ├── 0002_cart_cartitem.py
│       └── 0003_order_orderitem.py
└── venv/                 # Virtual environment (installed packages)
```

### File-by-file detail

| File | What it does | Why it exists |
|------|-------------|---------------|
| `manage.py` | Runs Django commands (`runserver`, `migrate`, `createsuperuser`) | You type `python manage.py runserver` to start the server |
| `config/settings.py` | Project settings: installed apps, database, authentication | Django needs to know which apps and packages are active |
| `config/urls.py` | Root URL dispatcher | Sends `/api/...` to `api/urls.py`, `/admin/` to Django admin, `/api/auth/login/` to JWT login |
| `config/wsgi.py` | WSGI application entry point | Used by production web servers to talk to Django |
| `config/asgi.py` | ASGI application entry point | Used by async web servers (Django Channels, etc.) |
| `api/apps.py` | App config (`name = 'api'`) | Registers the app with Django |
| `api/models.py` | Database table definitions | Defines Product, Cart, CartItem, Order, OrderItem |
| `api/serializers.py` | Model ↔ JSON converters | Converts database rows to JSON for API responses |
| `api/views.py` | Request handler functions | Contains the logic for each endpoint |
| `api/urls.py` | App URL dispatcher | Maps `/products/`, `/cart/`, `/checkout/` etc. to view functions |
| `api/admin.py` | Django admin registration | Currently empty — no models are registered to show in admin |
| `api/tests.py` | Automated tests | Currently just boilerplate (`from django.test import TestCase`) |
| `api/migrations/*.py` | Database schema history | Records how the database changed over time |
| `.env` | Secret configuration | Currently empty (0 bytes) |
| `db.sqlite3` | The actual database | SQLite stores all data in this single file |

> **Tip:** `wsgi.py` and `asgi.py` are like power sockets. `wsgi.py` is the standard socket most servers use; `asgi.py` is for async servers. You rarely edit them.

> **One-line summary:** `config/` holds project-wide settings and URLs; `api/` holds the actual e-commerce logic (models, views, serializers, URLs).

## 4. Every Change (Git History)

The repo has 8 commits. Here is what each one changed, why, and how it connects to other files.

| Commit | Message | What changed | Why / How it connects |
|--------|---------|-------------|----------------------|
| `4b1e87a` | First api endpoint is created | Created `hello` view + URL | The "Hello World" of the API. Links `api/urls.py` → `api/views.py` |
| `05706f7` | all apis created and working | Added product, register views | Core CRUD endpoints for products and user registration |
| `3a3db4a` | jwt authentication work is done | Added JWT login/refresh URLs in `config/urls.py`, JWT auth class in `settings.py` | Protects endpoints so only logged-in users can modify data |
| `c6c9d1f` | cart items added | Added `Cart`, `CartItem` models + migration `0002` | Introduced the shopping cart concept |
| `a8b760c` | post and get completed | Added cart GET/POST views | Lets users view cart and add items |
| `d0c74a5` | update and delete cart | Added `cart_item_detail` view for PUT/DELETE | Lets users change quantity or remove cart items |
| `8f90507` | orders created | Added `Order`, `OrderItem` models + migration `0003`, checkout view | Turns a cart into a confirmed order and reduces stock |
| `7414e80` | checkout completed | Serializers for Order/OrderItem, checkout finalization | Completes the checkout flow |

### ⚠️ Bug found during review

**`cart_item_detail` view exists but has no URL.**

`api/views.py` lines 309-398 define `cart_item_detail` (PUT/DELETE), but `api/urls.py` does NOT include a path for it. So users cannot update or delete individual cart items through the API even though the code exists.

**Fix needed:** Add to `api/urls.py`:

```python
path("cart/item/<int:pk>/", cart_item_detail, name="cart-item-detail"),
```

And import `cart_item_detail` in `api/urls.py`.

### ⚠️ Other observations

1. `.env` is empty (0 bytes). `settings.py` hardcodes `SECRET_KEY` and does not load `.env` with `python-dotenv` (even though `python-dotenv` is installed).
2. `api/admin.py` is empty — no models registered, so you cannot manage products/orders from the Django admin UI.
3. `api/tests.py` is just boilerplate — no real tests exist.
4. `stripe` and `psycopg2-binary` are installed but not used in the code.

> **One-line summary:** The project grew commit by commit: hello → products/register → JWT → cart models → cart views → cart item update/delete → orders/checkout. One bug: `cart_item_detail` has no URL.

## 5. Run Locally

Exact commands from a fresh laptop (Windows PowerShell shown).

### Step 1 — Clone and enter the folder

```bash
git clone <repo-url>
cd ecommerce_api
```

### Step 2 — Create and activate a virtual environment

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> **Tip:** If PowerShell blocks script execution, run: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

> **Warning:** There is no `requirements.txt` in the repo currently. If it is missing, install the packages manually:
> ```bash
> pip install django==6.1 djangorestframework==3.18.0 djangorestframework_simplejwt==5.5.1 python-dotenv==1.2.2
> ```

### Step 4 — Create `.env`

Create a file named `.env` in the project root:

```
SECRET_KEY=your-random-secret-key-here
DEBUG=True
```

Then load it in `config/settings.py` (currently NOT done — see Warning below):

```python
# Add near the top of config/settings.py
from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-!(v#7p-!c-2q_y+exh)%%2dg@j!8b66nbo)zzyab#twoc#-j-n')
DEBUG = os.getenv('DEBUG', 'True') == 'True'
```

> **Warning:** The current `SECRET_KEY` in `settings.py` is hardcoded and visible to everyone. Never commit a real secret key to git. Use `.env` instead.

### Step 5 — Run migrations

```bash
python manage.py migrate
```

This creates all database tables from the migration files:
- `0001_initial` → Product table
- `0002_cart_cartitem` → Cart, CartItem tables
- `0003_order_orderitem` → Order, OrderItem tables

### Step 6 — Create a superuser (for admin access)

```bash
python manage.py createsuperuser
```

Follow the prompts: username, email, password.

### Step 7 — Run the server

```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/api/hello/`

---

### Common Errors and Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `ModuleNotFoundError: No module named 'django'` | Virtual env not activated or Django not installed | Run `.\venv\Scripts\Activate.ps1` then `pip install django` |
| `django.core.exceptions.ImproperlyConfigured: Requested setting...` | `DJANGO_SETTINGS_MODULE` not set | Run commands from the project root (where `manage.py` is) |
| `python is not recognized` | Python not in PATH | Install Python from python.org and check "Add to PATH" |
| `Execution policy prevents running scripts` | PowerShell blocks `.ps1` | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `no such table: api_product` | Migrations not run | Run `python manage.py migrate` |
| `401 Unauthorized` on protected endpoints | Missing or expired JWT token | Get a token from `api/auth/login/` and include `Authorization: Bearer <token>` header |

> **One-line summary:** Create venv → install packages → create `.env` → `migrate` → `createsuperuser` → `runserver`.

## 6. Testing

### 6.1 Existing Tests

`api/tests.py` currently contains only boilerplate:

```python
# api/tests.py#L1-L2
from django.test import TestCase

# Create your tests here.
```

**There are no real tests yet.** Every endpoint is untested automatically.

### 6.2 Commands to Run Tests

```bash
# Run all tests
python manage.py test

# Run tests in one app
python manage.py test api

# Run one test file
python manage.py test api.tests

# Run one specific test class
python manage.py test api.tests.MyTestClass

# Run with more detail
python manage.py test --verbosity=2
```

### 6.3 Manual Tests for Each Endpoint

All URLs are relative to `http://127.0.0.1:8000`.

| URL | Method | Purpose | Auth | Sample Body |
|-----|--------|---------|------|-------------|
| `/api/hello/` | GET | Health check | No | — |
| `/api/auth/register/` | POST | Create user account | No | `{"username":"alice","email":"alice@test.com","password":"secret123"}` |
| `/api/auth/login/` | POST | Get JWT access token | No | `{"username":"alice","password":"secret123"}` |
| `/api/auth/refresh/` | POST | Get new access token using refresh token | No | `{"refresh":"<refresh_token>"}` |
| `/api/products/` | GET | List all products | No | — |
| `/api/products/` | POST | Create a product | Yes | `{"name":"T-Shirt","description":"Cotton","price":"19.99","stock":50}` |
| `/api/products/<id>/` | GET | Get one product | No | — |
| `/api/products/<id>/` | PUT | Update a product | Yes | `{"name":"T-Shirt v2","price":"24.99"}` |
| `/api/products/<id>/` | DELETE | Delete a product | Yes | — |
| `/api/cart/` | GET | View my cart | Yes | — |
| `/api/cart/` | POST | Add item to cart | Yes | `{"product":1,"quantity":2}` |
| `/api/cart/item/<id>/` | PUT | Update cart item quantity | Yes | `{"quantity":3}` |
| `/api/cart/item/<id>/` | DELETE | Remove cart item | Yes | — |
| `/api/checkout/` | POST | Convert cart to order | Yes | — |

> **Note:** `cart_item_detail` (PUT/DELETE) exists in `api/views.py` but has **no URL** in `api/urls.py`. Until you add the URL, those endpoints return 404.

#### Example curl commands

**Register a user:**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@test.com","password":"secret123"}'
```

**Login and get a token:**
```bash
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret123"}'
```
Response gives `access` and `refresh`. Save the `access` token as `$TOKEN`.

**List products:**
```bash
curl http://127.0.0.1:8000/api/products/
```

**Add to cart (with auth):**
```bash
curl -X POST http://127.0.0.1:8000/api/cart/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"product":1,"quantity":2}'
```

**Checkout:**
```bash
curl -X POST http://127.0.0.1:8000/api/checkout/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected checkout response (201 Created):**
```json
{
  "message": "Checkout successful",
  "order": {
    "id": 1,
    "user": 1,
    "items": [
      {"id": 1, "product": 1, "product_name": "T-Shirt", "quantity": 2, "price": "19.99"}
    ],
    "total_amount": "39.98",
    "status": "CONFIRMED",
    "created_at": "2026-..."
  }
}
```

### 6.4 Edge Cases to Try

| Edge Case | What to do | Expected result | Confirm in DB / Admin |
|-----------|-----------|-----------------|----------------------|
| Not enough stock | Add more to cart than product.stock | `400 Not enough stock` | Stock unchanged in `api_product` |
| Empty cart checkout | POST `/api/checkout/` with empty cart | `400 Cart is empty` | No `api_order` created |
| Unauthorized product POST | POST `/api/products/` without token | `401 Authentication required` | No new product |
| Wrong login password | POST `/api/auth/login/` with wrong password | `401` / token error | — |
| Delete product that has order items | DELETE a product referenced by OrderItem | Protected (PROTECT on_delete) → error | Product still exists |
| Register with short password | password shorter than 8 chars | `400` validation error | No user created |
| Update cart item to qty 0 | PUT quantity 0 | `400 Quantity must be at least 1` | Cart item unchanged |

**To confirm data in the database:**
```bash
python manage.py shell
```
Then in the shell:
```python
from api.models import Product, Order, CartItem
Product.objects.all()
Order.objects.all()
```

**Or use Django admin:** go to `http://127.0.0.1:8000/admin/`, log in with your superuser. (You must register models in `api/admin.py` first — see Missing Tests below.)

### 6.5 Missing Tests Worth Adding

1. **Test registration** — POST `/api/auth/register/` returns 201 and creates a User.
2. **Test login** — POST `/api/auth/login/` returns access + refresh tokens.
3. **Test product list** — GET `/api/products/` returns all products.
4. **Test product create requires auth** — POST without token returns 401.
5. **Test add to cart** — POST `/api/cart/` creates CartItem and links to user.
6. **Test stock validation in cart** — quantity > stock returns 400.
7. **Test checkout** — POST `/api/checkout/` creates Order, OrderItems, reduces stock, clears cart.
8. **Test checkout with empty cart** — returns 400.
9. **Test unauthenticated access to protected endpoints** — returns 401.
10. **Test product not found** — GET `/api/products/999/` returns 404.

Suggested test file structure (`api/tests.py`):

```python
from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from api.models import Product

class ProductAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='tester', password='pass1234')
        self.product = Product.objects.create(name='Item', description='d', price='10.00', stock=5)

    def test_list_products(self):
        response = self.client.get('/api/products/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_product_requires_auth(self):
        response = self.client.post('/api/products/', {'name': 'X', 'description': 'd', 'price': '1.00', 'stock': 1})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
```

> **One-line summary:** No real tests exist yet. Use `python manage.py test` to run them; manually test each endpoint with curl and check edge cases like insufficient stock and missing auth.

## 7. Glossary

| Term | One-line explanation | Real-life example |
|------|---------------------|-------------------|
| Django | A Python web framework for building websites quickly | A LEGO kit with pre-made pieces for building a house |
| Project | The whole Django website (folder `config/`) | A shopping mall building |
| App | One feature inside a Django project (folder `api/`) | One shop inside the mall |
| Model | A Python class that represents a database table | A ledger page with columns for product name, price, stock |
| Migration | A file that records database changes so they can be applied | A construction blueprint for adding a room to a house |
| View | A Python function that handles an HTTP request and returns a response | A shop assistant who takes your order and gives you a receipt |
| URL | A web address that Django matches to a view function | A street address that tells the mail carrier which house to visit |
| Serializer | Converts Django model data to JSON and back | A translator converting a handwritten note into a text message |
| JSON | A text format for sending data between server and browser | A text message you send to a friend |
| APIView | A decorator that turns a function into an API endpoint | A sign on a door saying "this window handles returns" |
| JWT | JSON Web Token — a signed token that proves who you are | An ID card you show to enter a secure building |
| Access token | Short-lived JWT used to authenticate requests | A day pass to the gym |
| Refresh token | Long-lived JWT used to get new access tokens | A membership card you use to get a new day pass |
| Middleware | Code that runs on every request/response | A security guard at the mall entrance checking bags |
| SQLite | A database stored in a single file (`db.sqlite3`) | A notebook where you write everything down |
| Superuser | An admin account with full access | The mall manager with keys to every shop |
| Virtual environment | A folder with its own installed Python packages | A toolbox with only the tools you need for one job |
| `.env` | A file with secret configuration (keys, passwords) | A sealed envelope with the alarm code |
| QuerySet | A database query result (list of model objects) | A shopping list of items to find in the store |
| ForeignKey | A field that links one model to another | A receipt that references a customer ID |
| OneToOneField | A field linking one model to exactly one other | A passport linked to one person |
| on_delete | What happens to related rows when the parent is deleted | If a shop closes, what happens to its employees? |
| CASCADE | Delete related rows when the parent is deleted | If the mall closes, all shops close too |
| PROTECT | Prevent deleting parent if related rows exist | You can't close a shop that still has unpaid orders |
| atomic transaction | All-or-nothing: if one step fails, everything is undone | A bank transfer where money leaves one account and arrives in another, or neither |
| Endpoint | A specific URL that does one thing | The checkout counter in a shop |
| Status code | A number telling if the request succeeded (200, 201, 400, 401, 404) | A traffic light: green = go, red = stop |
| Admin | Django's built-in admin interface (`/admin/`) | The manager's office where staff can see all records |
| requirements.txt | A list of Python packages to install | A shopping list of ingredients |
| venv | Virtual environment folder | An isolated kitchen for one recipe |

> **One-line summary:** The glossary defines every technical term used in this project, each with a real-life analogy.

## 8. Self-Check

Answer these questions to confirm you understand the project. Click each block to see the answer.

<details>
<summary><b>Q1.</b> What is the difference between the project and the app in this repo?</summary>
<p>The project is `config/` — it holds settings and root URLs for the whole website. The app is `api/` — it holds the e-commerce logic (models, views, serializers). One project can have many apps.</p>
</details>

<details>
<summary><b>Q2.</b> Trace a GET request to `/api/products/` step by step.</summary>
<p>1. Browser sends `GET /api/products/`. 2. `config/urls.py` sees `api/` and includes `api/urls.py`. 3. `api/urls.py` matches `products/` to the `products` view in `api/views.py`. 4. The view calls `Product.objects.all()` to get products from the database. 5. `ProductSerializer` converts them to JSON. 6. `Response()` sends JSON back to the browser.</p>
</details>

<details>
<summary><b>Q3.</b> Which models exist and what does each store?</summary>
<p>`Product` — items for sale (name, price, stock). `Cart` — one cart per user. `CartItem` — products inside a cart with quantity. `Order` — a completed purchase (user, total, status). `OrderItem` — products inside an order with quantity and price.</p>
</details>

<details>
<summary><b>Q4.</b> How does authentication work?</summary>
<p>Users log in at `/api/auth/login/` and get a JWT access token + refresh token. They send the access token in the `Authorization: Bearer <token>` header. `settings.py` sets `JWTAuthentication` as the default authentication class, so protected views check it automatically.</p>
</details>

<details>
<summary><b>Q5.</b> What happens during checkout?</summary>
<p>1. Check user is authenticated. 2. Get the user's cart. 3. Check cart is not empty. 4. Inside `transaction.atomic()`: check stock for each item, create an Order, create OrderItems, reduce product stock, clear the cart. 5. Return the order as JSON.</p>
</details>

<details>
<summary><b>Q6.</b> What bug did we find in the code?</summary>
<p>`cart_item_detail` view exists in `api/views.py` for PUT/DELETE, but there is no URL for it in `api/urls.py`. So those endpoints return 404. Fix: add `path("cart/item/<int:pk>/", cart_item_detail, name="cart-item-detail")`.</p>
</details>

<details>
<summary><b>Q7.</b> What is wrong with `.env` and `SECRET_KEY`?</summary>
<p>`.env` is empty (0 bytes). `SECRET_KEY` is hardcoded in `settings.py`, which is a security risk. Also, `python-dotenv` is installed but not used to load `.env`.</p>
</details>

<details>
<summary><b>Q8.</b> How do you run the project locally?</summary>
<p>`python -m venv venv` → activate → `pip install` → create `.env` → `python manage.py migrate` → `python manage.py createsuperuser` → `python manage.py runserver`.</p>
</details>

<details>
<summary><b>Q9.</b> How do you run all tests?</summary>
<p>`python manage.py test` runs all tests. `python manage.py test api` runs tests in the api app. There are currently no real tests in `api/tests.py` — only boilerplate.</p>
</details>

<details>
<summary><b>Q10.</b> What packages are installed and which are unused?</summary>
<p>Used: Django, djangorestframework, djangorestframework_simplejwt, python-dotenv. Installed but not used in code: stripe, psycopg2-binary, psycopg.</p>
</details>

---

### 2-Minute Script to Explain the Project

> "This is a Django REST API for an online shop. It has one project called `config` and one app called `api`. Users can register and log in with JWT tokens. They can browse products, add items to a cart, change quantities, and check out. During checkout, the code checks stock, creates an order and order items inside a database transaction, reduces product stock, and clears the cart. The URLs live in `config/urls.py` and `api/urls.py`, the logic is in `api/views.py`, the database tables are in `api/models.py`, and JSON conversion is in `api/serializers.py`. There's a bug: `cart_item_detail` has no URL. Tests are missing, and `.env` is empty with the secret key hardcoded."

---

## End of Guide

If you can answer all 10 self-check questions without looking, you understand this project completely. You can now explain it to anyone.