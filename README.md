# KrishiPlus

KrishiPlus is an agricultural marketplace and farming-support application. The backend is a Django REST API; the frontend is a React single-page application.

## App Architecture: Before and After

### Before

- The project consisted mainly of a Django 6.1 / Django REST Framework backend in `major_project/`.
- The `marketplace` app provided product, category, cart, order, seller, review, weather, mandi-price, soil-health, and crop-diagnosis endpoints.
- The database was configured directly for MySQL, with credentials in Django settings.
- `major_project/crop_doctor.html` was a standalone page for trying the crop-diagnosis endpoint. There was no integrated marketplace frontend.

```text
Browser / API client
        |
        v
Django REST API (/marketplace/)
        |
        +--> Marketplace models and MySQL
        +--> TensorFlow crop-diagnosis model
        +--> Weather and mandi-price services
```

### Changes made

- Added `frontend/`, a React + TypeScript + Vite application, and connected it to the existing Django API.
- Added frontend flows for account sign-up/sign-in, product browsing and search, cart updates, checkout, seller product listing, and crop-image diagnosis.
- Added role information to the backend sign-up and sign-in responses so the frontend can show buyer- or seller-specific navigation.
- Updated backend configuration to read the Django secret and MySQL connection settings from environment variables. SQLite is used when `MYSQL_DATABASE` is not set, which makes local development and tests possible without a configured MySQL server.
- Added root-level `.env.example`, `requirements.txt`, and `.gitignore` files.
- Styled the frontend to follow the provided Krishi Plus reference: left navigation, green accents, location header, weather panel, and category cards.

### After

```text
React + TypeScript + Vite frontend (frontend/)
        |  HTTP requests; token authentication
        v
Django REST API (/marketplace/)
        |
        +--> SQLite by default, or MySQL via environment configuration
        +--> Marketplace models and endpoints
        +--> TensorFlow crop-diagnosis model
        +--> Weather and mandi-price services
```

The frontend API base URL defaults to `http://127.0.0.1:8000/marketplace` and can be overridden with `VITE_API_URL`. Authentication tokens are stored in browser local storage.

## Current MVP scope

Implemented frontend routes cover the marketplace, login/sign-up, cart/checkout, crop diagnosis, and a seller product-listing page. Some reference sidebar links and the weather panel are currently presentation placeholders; they are not yet connected to their corresponding backend features.

The backend test command currently discovers **zero tests**. The project still needs backend test cases before test execution can validate application behavior.

## Run locally

### Backend

From `major_project/`:

```powershell
python -m pip install -r ..\requirements.txt
python manage.py migrate
python manage.py runserver
```

SQLite is selected by default. To use MySQL, set `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, and `MYSQL_PORT` in the environment. Set `DJANGO_SECRET_KEY` and any required external API keys as well. `.env.example` lists the supported variables.

### Frontend

From `frontend/`:

```powershell
npm install
npm run dev
```

Open the Vite URL printed in the terminal. To use a non-default API URL, set `VITE_API_URL` before starting or building the frontend.

## Tests and build

```powershell
# Backend, from major_project/
python manage.py test marketplace

# Frontend, from frontend/
npm run build
```
