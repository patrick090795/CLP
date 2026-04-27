# CLP

CLP is a full-stack ceremony rental platform with a React frontend and a Django backend. The current app includes authentication, catalog browsing, vendors, rentals, cart and checkout flows, and a Django admin experience.

## Stack

- Frontend: React 18, React Router, Redux, Bootstrap
- Backend: Django, Django REST Framework, Simple JWT
- Database: SQLite for local development

## Project Layout

- `Frontend/`: React application
- `Backend/`: Django project and app code
- `Backend/ceremo/`: Django project settings and URL configuration
- `Backend/ceremo_app/`: domain models, views, serializers, and API routes

## Local Setup

### Backend

From `Backend/`:

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver
```

The backend uses `db.sqlite3` for local development and exposes app routes from `ceremo_app`.

### Frontend

From `Frontend/`:

```powershell
npm install
npm start
```

The React development server runs on `http://localhost:3000`, and the Django backend can run locally from the `Backend/` app server.
Set `REACT_APP_API_BASE_URL` when the API is not available at the default local `http://127.0.0.1:8000/api`.

## Common Commands

Backend checks:

```powershell
cd Backend
.\.venv\Scripts\python.exe manage.py check
```

Frontend production build:

```powershell
cd Frontend
npm run build
```

## Current Notes

- Root-level generated dependencies and local environments are ignored in version control.
- The frontend README has not been restored yet, so this root README is the main project entrypoint.
- CORS in the Django settings currently allows the local frontend during development.
