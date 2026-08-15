# PinkBags, a Django E-Commerce Website

A full-stack e-commerce web application built with Python and Django, simulating an online bag/accessories store ("PinkBags"). It covers the core flows of a real online store: browsing products by category, viewing product details, an authenticated shopping cart with live totals and tax, checkout with shipping address capture, user authentication, and a REST API layer for products/categories.

> ## Academic Project Disclaimer
> This repository was built as a **university course project** for learning and academic assessment purposes. It is **not a production-ready application**, it uses Django's development server, a local SQLite database, a hardcoded flat tax rate, and does not implement a real payment gateway (checkout is simulated: submitting the shipping form simply marks the order "complete" and redirects to a confirmation page). It should not be deployed as-is for real commercial use without significant hardening (see [Known Limitations](#known-limitations-and-future-improvements)).

---

## Table of Contents
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Libraries & Dependencies](#libraries--dependencies)
- [Skills Demonstrated](#skills-demonstrated)
- [URL Routes](#url-routes)
- [Data Model](#data-model)
- [Project Structure](#project-structure)
- [File-by-File Breakdown](#file-by-file-breakdown)
- [How It Works](#how-it-works)
- [Getting Started](#getting-started)
- [Running Tests](#running-tests)
- [Known Limitations and Future Improvements](#known-limitations-and-future-improvements)
- [Acknowledgements](#acknowledgements)

---

## Features

- Homepage with a Glide.js hero carousel, a categories section, a "Trending" grid (fixed set of product IDs), and a "Featured/on sale" grid of products with a `discount > 0`
- Product catalog split across two hardcoded listing pages (`product.html` IDs 1-6, `product2.html` IDs 7-12) with simple pagination links between them
- A dynamic product detail page with a jQuery-powered image zoom effect and 4 randomly suggested related products
- An authenticated shopping cart: every logged-in user gets a `Customer` profile and an in-progress `Order` (`complete=False`) that acts as their cart; items are `OrderItem`s tied to that order
  - Live subtotal, 5% tax, and grand total calculated server-side on every cart view
  - Add/remove quantity via an AJAX endpoint (`updateItem`) that reads a JSON body and returns a `JsonResponse`
  - A separate server-rendered remove-from-cart route that decrements or deletes an `OrderItem`
  - The "Proceed To Checkout" button is hidden automatically when the cart is empty
- Checkout flow: `process_checkout` captures name/email/address/city/state/zip, creates a `ShippingAddress` linked to the order, marks the order `complete=True`, then redirects to a confirmation page
- User authentication: custom signup (creates a `User` plus a linked `Customer`), login/logout using Django's built-in `authenticate`/`login`/`logout`, with `@login_required` guarding the cart and checkout-processing views
- A REST API layer: `ProductViewSet` and `CategoryViewSet` (Django REST Framework `ModelViewSet`s) exposing full CRUD over products/categories, independent of the server-rendered storefront
- Image zoom and slider effects for a richer browsing experience
- A Django Admin panel for managing all six models
- Static informational pages: About Us, Terms & Conditions, Shipping Policy, Payment Confirmation
- A standalone performance testing script for benchmarking the app

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Backend Framework | Django 5.1.2 (MVT architecture) |
| REST API | Django REST Framework (`rest_framework.viewsets.ModelViewSet`) |
| Database | SQLite3 (`db.sqlite3`), Django's default dev database |
| Auth | Django's built-in `django.contrib.auth` (`User` model plus a custom `Customer` profile) |
| Frontend | HTML5, CSS3, vanilla JavaScript, jQuery-based plugins |
| Templating | Django Template Language (DTL) |
| Static/Media Handling | Django's built-in `staticfiles`/`ImageField` (Pillow-backed) |
| Server Interfaces | WSGI (`wsgi.py`) and ASGI (`asgi.py`) |

## Libraries & Dependencies

- **Django** (5.1.2), the core web framework (models, views, templates, admin, auth, ORM)
- **djangorestframework**, confirmed in use via `rest_framework.viewsets` and `ProductSerializer`/`CategorySerializer`, powering `ProductViewSet`/`CategoryViewSet`
- **Pillow**, required by Django's `ImageField` (used on `Product.image`)
- **Boxicons**, icon font library, loaded via CDN (`unpkg.com/boxicons`) in `base.html` for the nav/cart/user icons
- **Glide.js 3.4.1**, carousel/slider library, loaded via CDN in `index.html`, powering the homepage hero banner
- **jQuery 3.4.0**, loaded via CDN specifically on the product-detail page, required by the `zoomsl.min.js` zoom plugin
- **selenium**, used in `tests.py` for a browser-automation (functional) test; requires a matching ChromeDriver on the machine running the tests
- **requests**, used by `performance_test.py` to fire HTTP requests at the running dev server

> If a `requirements.txt` isn't already in the repo, add one (`pip freeze > requirements.txt`) so grading/reviewers can install exact dependency versions with one command.

## Skills Demonstrated

- **Relational data modeling**, five interrelated models (`Customer`, `Category`, `Product`, `Order`, `OrderItem`, `ShippingAddress`) with `OneToOneField`, `ForeignKey`, `SET_NULL`/`CASCADE` deletion strategies, and computed `@property` fields (`get_cart_total`, `get_cart_items`, `shipping`)
- **The "cart as incomplete order" pattern**, instead of a session-based cart, every authenticated user's in-progress cart is an `Order` row with `complete=False`, fetched via `get_or_create()`; checkout simply flips `complete` to `True`
- **Server-side business logic**, computing subtotal, a flat 5% tax, and grand total on every cart render; annotating each `OrderItem` with a `total_price` at request time
- **AJAX and Django integration**, the `updateItem` view parses a raw JSON request body (`json.loads(request.body)`) and returns a `JsonResponse`, bridging `cart.js` on the front end with the ORM on the back end
- **Authentication and authorization**, custom signup/login views on top of `django.contrib.auth`, `@login_required` decorators to gate cart/checkout, and a one-to-one `Customer` profile extending Django's `User`
- **Django Admin customization**, registering models so store content can be managed without custom CRUD views
- **REST API design**, `ModelViewSet`s plus serializers for `Product`/`Category`, demonstrating DRF fundamentals independent of the template-rendered views
- **Database migrations**, iteratively evolving the schema (`0001` initial, `0002` altering `Category` fields, `0003` adding `discount`/`image` to `Product`)
- **Template inheritance**, a shared `base.html` extended by every page, with cart-item counts/context passed into nearly every view
- **A layered testing strategy**, `products/tests.py` deliberately demonstrates four different testing levels: unit tests (`OrderModelTest`, checking `Order.get_cart_total`/`get_cart_items` in isolation), integration tests (`UserLoginTest`, using Django's test client to exercise the full login view and redirect chain), functional/UI tests (`FunctionalTest`, driving a real Chrome browser with Selenium to click through the login form), and a basic security test (`SecurityTest`, verifying user creation)
- **Load/performance testing**, `performance_test.py` uses `concurrent.futures.ThreadPoolExecutor` to fire 100 requests (10 workers) at the homepage and reports per-request and total timing, a simple but genuine demonstration of measuring response time under concurrency
- **Front-end/back-end integration via data attributes**, add-to-cart controls carry `data-product`/`data-action` attributes that `cart.js` reads to know which product and action (`add`/`remove`) to POST to the `update_item` endpoint
- **CSRF-aware AJAX**, `base.html` includes a hand-rolled `getToken('csrftoken')` helper that reads Django's CSRF cookie, needed so `cart.js`'s AJAX POST requests to `updateItem` pass CSRF validation
- **Auth-gated UI states in templates**, every product grid (`index.html`, `product.html`, `cart.html`, `product_details.html`) branches on `{% if user.is_authenticated %}`: logged-in users get a clickable `update_cart` icon; guests get the same icon wrapped in a link to `{% url 'login' %}` instead, a template-level guard that complements (rather than replaces) the `@login_required` decorator on the view side
- **Third-party JS library integration**, Glide.js (hero carousel) and a jQuery-based zoom plugin (`zoomsl.min.js`) are both wired up via CDN plus local static files, showing familiarity with integrating external front-end libraries into a server-rendered Django app

## URL Routes

All routes are defined in `products/urls.py` and mounted at the site root (via `pinkbags/urls.py`).

**REST API** (via a DRF `DefaultRouter`, mounted under `/api/`):

| Route | Provides |
|---|---|
| `/api/products/` | `GET` (list), `POST` (create) |
| `/api/products/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` on a single product |
| `/api/categories/` | `GET` (list), `POST` (create) |
| `/api/categories/<id>/` | `GET`, `PUT`, `PATCH`, `DELETE` on a single category |

**Storefront pages:**

| Route | View | Name |
|---|---|---|
| `/` | `index` | `index` |
| `/about/` | `about` | `about` |
| `/product/` | `product` | `product` |
| `/product2/` | `product2` | `product2` |
| `/product/<id>/` | `product_details` | `product_details` |
| `/cart/` | `cart` | `cart` |
| `/update_item/` | `updateItem` | `update_item` |
| `/remove-from-cart/<item_id>/` | `remove_from_cart` | `remove_from_cart` |
| `/checkout/` | `checkout` | `checkout` |
| `/checkout/process/` | `process_checkout` | `process_checkout` |
| `/checkout/confirmation/` | `payment_confirmation` | `payment_confirmation` |
| `/login/` | `login_page` | `login` |
| `/login/authenticate/` | `login_view` | `login_view` |
| `/signup/` | `signup_page` | `signup` |
| `/signup/register/` | `signup_view` | `signup_view` |
| `/logout/` | `logout_view` | `logout` |
| `/terms/` | `terms` | `terms` |

> Note: `product`/`product2` and `login`/`login_view` are deliberately split into a "page" route (renders the form/listing) and an "action" route (processes the POST), a common Django pattern for keeping GET and POST handling in separate, single-purpose view functions.

## Data Model

| Model | Key Fields | Notes |
|---|---|---|
| `Customer` | `user` (1-to-1 with `User`), `name`, `email` (unique) | Created automatically on signup; represents the storefront-facing identity of a Django `User`. |
| `Category` | `name`, `description` | Simple grouping for products. |
| `Product` | `name`, `description`, `price` (decimal), `category` (FK), `stock`, `created_at`, `image`, `discount` | `discount` and `image` were added in a later migration (`0003`); `discount > 0` drives the homepage's "on sale" section. |
| `Order` | `customer` (FK, nullable), `date_ordered`, `complete`, `transaction_id` | Doubles as the user's cart while `complete=False`; exposes `get_cart_total`, `get_cart_items`, and `shipping` as computed properties. |
| `OrderItem` | `product` (FK), `order` (FK), `quantity`, `date_added` | A line item; `get_total` = `product.price * quantity`. |
| `ShippingAddress` | `customer`, `order`, `address`, `city`, `state`, `zipcode`, `date_added` | Created at checkout time and linked to the completed order. |

## Project Structure

```
pinkbags-django/
├── manage.py                          # Django's CLI entry point
├── db.sqlite3                         # Local SQLite database
├── performance_test.py                # Standalone script to benchmark app performance
│
├── pinkbags/                          # Django PROJECT package (global config)
│   ├── __init__.py
│   ├── settings.py                    # Global settings (apps incl. rest_framework, DB, static/media, templates)
│   ├── urls.py                        # Root URL router
│   ├── wsgi.py                        # WSGI entry point
│   └── asgi.py                        # ASGI entry point
│
├── products/                          # Django APP: the store's core functionality
│   ├── __init__.py
│   ├── apps.py                        # App config for "products"
│   ├── admin.py                       # Registers all six models with the Django Admin
│   ├── models.py                      # Customer, Category, Product, Order, OrderItem, ShippingAddress
│   ├── serializers.py                 # DRF serializers (ProductSerializer, CategorySerializer)
│   ├── views.py                       # All request handlers + ProductViewSet / CategoryViewSet
│   ├── urls.py                        # App-level URL routes, incl. the DRF router
│   ├── tests.py                       # Unit, integration, functional (Selenium), and security tests
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_alter_category_description_alter_category_name_and_more.py
│   │   └── 0003_product_discount_product_image.py
│   └── templates/
│       ├── base.html                  # Master layout: nav, cart badge, CSRF helper, footer
│       └── products/
│           ├── index.html             # Homepage: hero carousel, categories, trending, on-sale
│           ├── product.html           # Product listing, IDs 1-6, with pagination
│           ├── product2.html          # Product listing, IDs 7-12
│           ├── product_details.html   # Single product + image zoom + 4 random suggestions
│           ├── cart.html              # Cart with subtotal/tax/grand total
│           ├── checkout.html          # Shipping details form
│           ├── payment_confirmation.html  # Static order confirmation page
│           ├── login.html             # Login form
│           ├── signup.html            # Signup form
│           ├── about.html             # Static About Us content
│           └── terms.html             # Terms & Conditions + Shipping Policy
│
└── static/
    ├── css/styles.css
    ├── js/
    │   ├── index.js                   # Mobile nav toggle + delayed promo popup
    │   ├── cart.js                    # Wires update_cart clicks to the updateItem AJAX endpoint
    │   ├── slider.js                  # Initializes the Glide.js hero carousel
    │   └── zoomsl.min.js              # Third-party jQuery image zoom plugin
    └── images/                        # banners, hero images, category & product photos
```

> Note on image filenames: files like `product-10_sLmC4em.jpg` have a random suffix, this is Django's default file storage behavior when an uploaded file's name already exists in the media/static folder (it appends a random string to avoid overwriting). This tells us product images were uploaded through the app/admin rather than hand-placed.

## File-by-File Breakdown

### Project config (`pinkbags/`)

| File | Purpose |
|---|---|
| `settings.py` | Django 5.1.2 project settings. Registers `products` and `rest_framework` as installed apps; uses SQLite; app-directory templates (`APP_DIRS: True`, no shared `TEMPLATES['DIRS']`); `STATIC_URL = 'static/'` with `STATICFILES_DIRS` pointing at the project's `static/` folder; `MEDIA_URL = '/images/'` with `MEDIA_ROOT` pointing at `static/images` (uploaded product images are written directly into the static images folder, see [Known Limitations](#known-limitations-and-future-improvements)); `DEBUG = True` and a placeholder `SECRET_KEY`, as expected for a dev/course project. |
| `urls.py` | Root URL dispatcher, includes `products.urls` and the Django admin site. |
| `wsgi.py` / `asgi.py` | Standard deployment entry points, auto-generated by `startproject`. |

### Core app (`products/`)

| File | Purpose |
|---|---|
| `models.py` | Defines the six models described in [Data Model](#data-model), including the "cart is incomplete order" relationship at the heart of the app. |
| `serializers.py` | `ProductSerializer` / `CategorySerializer`, both `ModelSerializer`s with `fields = '__all__'`, every model field (including `stock`, `discount`, timestamps) is exposed as-is through the API. |
| `views.py` | All request handlers, see [How It Works](#how-it-works) for the detailed flow of each. |
| `urls.py` | Registers `ProductViewSet`/`CategoryViewSet` on a DRF `DefaultRouter` mounted at `/api/`, then defines the 17 storefront routes (pages + form-processing actions), see [URL Routes](#url-routes). Also appends `static()` URL patterns so `MEDIA_URL` is served in development. |
| `admin.py` | Registers all six models (`Product`, `Category`, `Customer`, `Order`, `OrderItem`, `ShippingAddress`) with Django's default admin site, no custom `ModelAdmin` classes, so the admin uses Django's default list/detail views for each. |
| `apps.py` | Standard `ProductsConfig(AppConfig)`, just registers the app name and default auto-field type; no custom `ready()` logic (e.g., no signal registration). |
| `tests.py` | Four test classes covering different testing levels, see [Skills Demonstrated](#skills-demonstrated). Note the `FunctionalTest` class spins up a real Selenium-controlled Chrome browser and points it at `http://127.0.0.1:8000/login/`, so (like `performance_test.py`) it also depends on the dev server running separately, rather than using Django's `LiveServerTestCase`. |
| `migrations/` | Version-controlled schema history, `0001` creates the initial tables, `0002` refines `Category` fields, `0003` adds `discount`/`image` to `Product`. |

### Templates (`products/templates/`)

| File | Purpose |
|---|---|
| `base.html` | Master layout extended by every page. Includes Boxicons (via CDN) and `styles.css`; a fixed header with a top contact bar, logo, nav links (Home/Shop/Terms/About/Contact), a user icon linking to `/login/`, a search shortcut linking to the homepage's category anchor, and a cart icon showing a live `{{ cartItems }}` count. A `Log Out` link appears only `{% if user.is_authenticated %}`. Also defines a page-wide `getToken('csrftoken')` JS helper (reads the CSRF cookie for AJAX calls) and exposes `{% block content %}`/`{% block extra_head %}`/`{% block extra_js %}` for child templates to fill in. Ends with a shared contact/support section and a footer with informational/useful links and social icons. |
| `index.html` | Homepage. A Glide.js hero carousel (2 slides, initialized via `slider.js`) sits above a Categories section (3 static category images linking to `product`), a Trending grid (`trending_products`), a promo banner, and a Featured grid (`on_sale_products`). Both product grids show a discount badge when set, and gate the cart-icon behavior on `user.is_authenticated`. |
| `product.html` | "All Products" grid over `products` (IDs 1-6), same card layout as the homepage grids, plus a simple pagination section linking to `product` (page 1) and `product2` (page 2). |
| `product2.html` | The second half of the catalog (IDs 7-12), same layout as `product.html`. |
| `product_details.html` | Single-product page with a zoomable main image (jQuery + the `zoomsl.min.js` plugin, initialized inline via `$("#zoom").imagezoomsl(...)`), a breadcrumb, an auth-gated "Add To Cart" button/link (guests get a link to `/login/?next=<current path>`), the product description, and a Related Products grid identical in structure to the one on `cart.html`/`index.html`. |
| `cart.html` | Table of `items` (each row: product image/name/price, a "remove" link to `remove_from_cart`, an editable quantity span tagged `data-item-id`, and the pre-computed `item.total_price`), then a totals table (subtotal/tax/grand_total). A small inline script reads `{{ order.shipping }}` and hides the "Proceed To Checkout" button when it renders as the string `'False'`. Below the cart, a Related Products section mirrors the pattern used elsewhere. |
| `checkout.html` | A plain HTML `<form method="POST" action="{% url 'process_checkout' %}">` with `{% csrf_token %}` and fields `name`, `email`, `address`, `state`, `city`, `zip`, all `required`. Note: `process_checkout` reads `email` from the POST data but never stores it (`ShippingAddress` has no `email` field), so it's effectively collected and discarded, see [Known Limitations](#known-limitations-and-future-improvements). |
| `login.html` | A form posting to `login_view` with `username`/`password` fields and a "Remember me" checkbox that has no corresponding backend logic (Django's `login_view` doesn't read a `remember` field), so it's currently decorative. Displays Django `messages` (e.g., "Invalid credentials.") above the form. |
| `signup.html` | A form posting to `signup_view` with `username`, `password`, `psw-repeat`, and the same non-functional "Remember me" checkbox as `login.html`. Note: the template's field is named `username`, while `signup_view` actually reads `email`/`psw`/`psw-repeat` from `request.POST`, a naming mismatch worth checking against the live form behavior. |
| `about.html` | Fully static marketing copy about the "Pink Bags" brand story, philosophy, craftsmanship, and product range (Handbags/Purses/Backpacks). No dynamic content beyond the standard base-template context. |
| `terms.html` | Two static sections in one template: a numbered Terms & Conditions (eligibility, pricing, cancellations, returns, IP, liability, governing law listed as "Iran") anchored at `#terms`, and a Shipping Policy (shipping options, costs, international shipping, tracking, damaged items) anchored at `#shippingguide`, both anchors match the links in `base.html`'s footer. Note: the free-shipping threshold is written as orders over "$30000", likely intended as $300, worth double-checking. |
| `payment_confirmation.html` | A minimal static "Thank you for your order" page; it does not display any order number, items, or totals from the just-completed order. |

### Front-end JavaScript (`static/js/`)

| File | Purpose |
|---|---|
| `index.js` | Two independent, defensively-guarded (`if (element) {...}`) behaviors: toggling the `.open` class on `.nav-list` when `.hamburger` is clicked (mobile nav), and showing a `.popup` element about 1 second after page load (closable via a `.popup-close` button), a simple marketing/promo popup pattern. |
| `slider.js` | Initializes the homepage's Glide.js carousel (`#glide_1`) as a single-slide-at-a-time, hover-pauses carousel with an 800ms linear transition; autoplay is present in the code but currently commented out. |
| `cart.js` | Wires up `.update_cart` elements to the `updateItem` endpoint. See the detailed walkthrough (and a real bug) in [How It Works](#how-it-works) and [Known Limitations](#known-limitations-and-future-improvements). |
| `zoomsl.min.js` | Third-party, minified jQuery plugin (`imagezoomsl`, by Sergey Zaragulov) providing the hover-zoom/magnifier effect on the product-detail page's main image. |

### Root-level scripts

| File | Purpose |
|---|---|
| `manage.py` | Django's command-line utility. |
| `performance_test.py` | Fires 100 GET requests at `http://127.0.0.1:8000/` using a `ThreadPoolExecutor` with 10 concurrent workers, timing each request in milliseconds and printing a total elapsed time, a lightweight load test that requires the dev server to already be running. |
| `db.sqlite3` | The local development database file. |

## How It Works

1. **Routing:** `pinkbags/urls.py` delegates store paths to `products/urls.py`, which maps them to the view functions below (plus the DRF viewsets for `/api/`-style endpoints).
2. **"Cart" is the user's current incomplete order:** Almost every view follows the same pattern: if the request is from an authenticated user, it fetches `request.user.customer`, then does `Order.objects.get_or_create(customer=customer, complete=False)`. That order is the cart. `order.orderitem_set.all()` gives the cart's line items, and `order.get_cart_items` (a model property) gives the total item count shown in the nav.
3. **Homepage (`index`):** Pulls a fixed set of "trending" product IDs (`1-8`) and up to 4 products where `discount > 0` for the "on sale" section.
4. **Product listings (`product` / `product2`):** Rather than paginating dynamically, the two views hardcode two ID ranges (`1-6` and `7-12`) to split the catalog across two pages, with a small pagination control linking between them.
5. **Product detail (`product_details`):** Fetches one product by ID (404s if missing) and shows 4 randomly ordered products (`Product.objects.order_by('?')[:4]`) as suggestions, and initializes a jQuery zoom plugin on the main image.
6. **Viewing the cart (`cart`, login required):** Recomputes `subtotal` (sum of `quantity x price` across items), applies a hardcoded `tax_rate = 0.05`, and adds them for `grand_total`, all recalculated fresh on every page load rather than being stored.
7. **Updating quantities (`updateItem`):** An AJAX-only JSON endpoint. `cart.js` posts `{ productId, action: "add" | "remove" }`; the view gets/creates the matching `OrderItem`, increments or decrements `quantity`, deletes the item if it drops to 0, and returns a `JsonResponse`.
8. **Removing an item (`remove_from_cart`):** A normal (non-AJAX) redirect-based route, decrements quantity by 1, or deletes the `OrderItem` outright if quantity is already 1.
9. **Checkout, `checkout` then `process_checkout`:** `checkout` just renders the form with current cart context. On submit, `process_checkout` (login required) grabs the customer's incomplete order, creates a `ShippingAddress` from the posted form fields, flips `order.complete = True`, and redirects to `payment_confirmation`, no real payment processor is called.
10. **Auth (`signup_view` / `login_view` / `logout_view`):** Signup validates matching passwords and email uniqueness, creates a `User` (using the email as the username) plus a linked `Customer`, then logs the user in immediately. Login uses Django's `authenticate()`/`login()`; invalid credentials show a message and redirect back to the login page.
11. **REST API (`ProductViewSet` / `CategoryViewSet`):** Standard DRF `ModelViewSet`s exposing full CRUD (list, retrieve, create, update, delete) over `Product`/`Category`, independent of and in parallel to the template-rendered storefront, wired up via a `DefaultRouter` in `products/urls.py`.
12. **Admin:** Store owners manage all six models at `/admin/`, changes reflect immediately on the storefront and API.
13. **Guest (unauthenticated) users:** Views that don't require login fall back to an empty cart (`items = []`, `order = {'shipping': True}`, `cartItems = 0`) so templates can render safely without a real `Order`/`Customer`.
14. **Static/media file serving:** `settings.py` points both `STATICFILES_DIRS` and `MEDIA_ROOT` at variations of the same `static/` folder (`MEDIA_ROOT` = `static/images`), and `products/urls.py` appends Django's `static()` helper so uploaded images are servable in development, this is why the repo's image files (e.g. `product-10_sLmC4em.jpg`) sit directly alongside the hand-placed asset images rather than in a separate `media/` directory.
15. **Nav and cart badge:** `base.html` renders `{{ cartItems }}` inside the cart icon on every page (since nearly every view passes `cartItems` in its context), giving the user a live item count without a page-specific template needing to handle it.
16. **Client-side "add to cart", and a real bug in `cart.js`:** Elements with the `update_cart` class carry `data-product="{{ product.id }}"` and `data-action="add"`. `cart.js` actually contains two separate blocks that both attach click listeners to these elements:
    - The first block checks a global `var user = '{{request.user}}'` (defined inline in `base.html`) against the string `'AnonymousUser'`. If the user is authenticated, it calls `updateUserOrder(productId, action)`, which POSTs to `/update_item/` with the CSRF token from `getToken('csrftoken')` and reloads the page on success. For anonymous users it just logs to the console and does nothing further.
    - The second block, wrapped in `DOMContentLoaded`, re-attaches a second click listener to the same elements. It tries to read `"{{ user.is_authenticated }}"` as a template variable, but `cart.js` is a static JavaScript file (not passed through Django's template engine), so that string is never substituted and stays as the literal text at runtime. Since it never equals `"False"`, the intended login-redirect branch never runs; instead it calls `updateCart(productId, action)`, a function that is never defined anywhere in the file (only `updateUserOrder` exists), which throws a `ReferenceError` in the browser console.
    - Net effect: an authenticated click fires both listeners (so `updateUserOrder` may run twice, alongside a thrown error from the second listener), and the "redirect anonymous users to login" behavior implied by the second block never actually triggers, since anonymous browsing never reaches this file's Django-template-style string with a real value. See [Known Limitations](#known-limitations-and-future-improvements).
17. **Conditional checkout button:** `cart.html` hides the "Proceed To Checkout" button when `{{ order.shipping }}` renders as `'False'`, since `Order.shipping` is a model property that returns `True` only if the order has at least one `OrderItem`, this effectively hides checkout on an empty cart.
18. **Guest browsing, auth-gated cart actions:** Anyone can browse `index.html`, product listings, and product-detail pages, but every "add to cart" control is conditional: authenticated users see a clickable `update_cart` icon/button; guests see the identical icon wrapped in a link to `{% url 'login' %}` (with `?next=` on the product-detail page, so login redirects back afterward). This is a template-side UX nudge layered on top of the `@login_required` guard on `cart`/`process_checkout`.
19. **Checkout form into `process_checkout`:** `checkout.html`'s form posts `name`, `email`, `address`, `state`, `city`, `zip`. The view reads all of these, but only `address`/`city`/`state`/`zip` end up on the created `ShippingAddress` row; `name` and `email` are captured by the form but not persisted anywhere, since neither `ShippingAddress` nor `Order` has a matching field.

---

## Getting Started

```bash
# 1. Clone the repository
git clone https://github.com/XanaChihiroFZ/Python-and-Django-E-commerce-Website.git
cd Python-and-Django-E-commerce-Website/pinkbags-django

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install django djangorestframework pillow
# (or, if a requirements.txt exists: pip install -r requirements.txt)

# 4. Apply database migrations
python manage.py migrate

# 5. (Optional) Create an admin user
python manage.py createsuperuser

# 6. Run the development server
python manage.py runserver
```

Then open http://127.0.0.1:8000/ in your browser. The Django admin is available at http://127.0.0.1:8000/admin/.

## Running Tests

```bash
# Install the extra test dependency
pip install selenium

# Django's built-in test runner (runs unit, integration, functional, and security tests)
python manage.py test products
```

Before running `python manage.py test`:
- The `FunctionalTest` class in `tests.py` drives a real Chrome browser via Selenium and points it at `http://127.0.0.1:8000/login/` directly (rather than Django's `LiveServerTestCase`), so you must have the dev server running separately (`python manage.py runserver`) in another terminal first, and a matching ChromeDriver installed and on your `PATH`.
- That same test also logs in with hardcoded credentials (`sauce` / `packetforsale0`) that must already exist as a real user in your database for the test to pass, worth swapping for a user created in `setUp()`/fixtures if you want the test suite to be fully self-contained.

```bash
# Standalone performance/load test, also requires the dev server to be running
python manage.py runserver &
python performance_test.py
```
`performance_test.py` sends 100 GET requests to the homepage using 10 concurrent threads and prints per-request timing plus the total elapsed time.

## Known Limitations and Future Improvements

Since this is an academic project, some intentional simplifications exist:

- No real payment gateway (e.g., Stripe/PayPal) is integrated; checkout only records a `ShippingAddress` and flips `Order.complete`
- Hardcoded tax rate (`0.05`) rather than a configurable/location-based rate
- Hardcoded product ID lists on the homepage and both product-listing views (e.g., `[1, 2, 3, 4, 5, 6, 7, 8]`) instead of dynamic pagination or category filtering, this breaks if products are added or removed
- `cart.js` attaches two separate, conflicting click handlers to `.update_cart` elements (see [How It Works](#how-it-works), point 16): authenticated clicks can double-fire the cart update and also throw a `ReferenceError` (calling an undefined `updateCart` function), and the apparent "redirect anonymous users to login" logic in the second handler never actually fires, because it compares against a literal, un-rendered Django template string
- `checkout.html` collects `name` and `email` that are silently discarded, `process_checkout` reads both from the POST data but neither `ShippingAddress` nor `Order` has a field to store them, so an order's contact name/email isn't actually retained anywhere after checkout
- The "Remember me" checkbox on `login.html`/`signup.html` is non-functional, it's rendered and always pre-checked, but neither view reads a `remember` field, so it has no effect on session behavior
- `signup.html`'s visible field is named `username`, while `signup_view` reads `email`/`psw`/`psw-repeat` from the POST body, worth verifying this mismatch doesn't silently break signup in the live app
- SQLite isn't suited for production/concurrent traffic; a real deployment would use PostgreSQL/MySQL
- `SECRET_KEY` is hardcoded in `settings.py` rather than loaded from an environment variable, fine for a course submission, but worth flagging as a practice to avoid going forward (never commit a real secret key to version control)
- `MEDIA_ROOT` is nested inside `STATICFILES_DIRS` (`static/images`), convenient in development, but this can cause conflicts with `collectstatic` in a production deployment, where static and user-uploaded media are normally kept in separate directories/storage backends
- Serializers use `fields = '__all__'`, so every model field is exposed through `/api/products/` and `/api/categories/` with no field-level restriction, acceptable here since nothing sensitive is stored on those models, but worth being explicit about which fields are exposed as the app grows
- `admin.py` uses default `admin.site.register()` calls with no custom `ModelAdmin` (e.g., no `list_display`, `search_fields`, or `list_filter`), so the admin UI is functional but unoptimized for browsing large datasets
- The header's user icon always links to `/login/`, even for already-authenticated users, there's no "My Account"/profile link, just a separate "Log Out" item that appears when logged in, so a logged-in user has no obvious way back to a profile/order-history page
- The functional (Selenium) and performance tests both hit a hardcoded `http://127.0.0.1:8000/` rather than Django's test-server utilities, so they only work with the dev server manually running on the default port, they won't run as part of a fully automated `manage.py test` pass in CI as-is
- `terms.html` lists a free-shipping threshold of orders over "$30000", likely intended as $300, worth a quick content check
- `payment_confirmation.html` shows a generic thank-you message with no order number or summary of what was purchased

## Acknowledgements

This project was developed as part of a university course assignment to demonstrate practical, full-stack web development skills using Python and Django, covering relational data modeling, authenticated e-commerce flows (cart, checkout, order history), REST API design with Django REST Framework, and basic application testing. It is shared publicly for educational and portfolio purposes.
