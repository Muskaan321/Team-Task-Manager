# Team Task Manager

A production-ready project and task management platform built with Django, Django REST Framework, PostgreSQL, React, Vite, and TailwindCSS. It supports JWT authentication, refresh tokens, role-based access control, analytics, team and project assignment, and Railway deployment. For local development, it can also run on SQLite with zero external setup.

## Features

- JWT authentication with access and refresh tokens
- Role-based permissions for `Admin` and `Member`
- Project CRUD with member assignment
- Task CRUD with assignee validation and member-safe status updates
- Dashboard analytics with recent activity and task status breakdowns
- Search, filters, pagination-ready REST APIs
- Centralized exception handling and reusable response envelopes
- Responsive React dashboard with protected routes, toast notifications, modals, and persistent login
- PostgreSQL schema migrations with Django
- Demo seed script for local development
- Swagger/OpenAPI docs at `/api/docs`

## Tech Stack

### Backend

- Django
- Django REST Framework
- PostgreSQL
- `djangorestframework-simplejwt`
- `drf-spectacular`
- Gunicorn

### Frontend

- React
- Vite
- TailwindCSS
- Axios
- React Router

### Deployment

- Railway

## Project Structure

```text
backend/
  apps/
    common/
    users/
    workspace/
  config/
  manage.py
  scripts/
  requirements.txt
  Procfile

frontend/
  src/
    pages/
    components/
    layouts/
    services/
    hooks/
    context/
    routes/
```

## Roles and Permissions

### Admin

- Create, update, delete projects
- Add and remove project members
- Create, update, delete tasks
- Assign tasks
- View every user
- Access full analytics

### Member

- View only projects they belong to
- View tasks within assigned projects
- Update only the status of their own assigned tasks
- Access personal dashboard and profile

## Environment Variables

### Backend

Copy [backend/.env.example](/C:/Dev/Team%20Task%20Manager/backend/.env.example) to `backend/.env`.

```env
SECRET_KEY=change-this-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
FRONTEND_URL=http://localhost:5173
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Optional for PostgreSQL:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/team_task_manager
```

### Frontend

Copy [frontend/.env.example](/C:/Dev/Team%20Task%20Manager/frontend/.env.example) to `frontend/.env`.

```env
VITE_API_URL=http://localhost:8000/api
```

## Local Setup

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python scripts/seed.py
python manage.py runserver
```

If `DATABASE_URL` is omitted, Django will use a local SQLite database at [backend/db.sqlite3](/C:/Dev/Team%20Task%20Manager/backend/db.sqlite3).

API docs:

- Swagger: [http://localhost:8000/api/docs](http://localhost:8000/api/docs)
- ReDoc: [http://localhost:8000/api/redoc](http://localhost:8000/api/redoc)

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

- [http://localhost:5173](http://localhost:5173)

## Seed Credentials

- Admin: `admin@example.com` / `Admin@12345`
- Member: `user1@example.com` / `Member@12345`
- Member: `user2@example.com` / `Member@12345`
- Member: `user3@example.com` / `Member@12345`

## API Endpoints

### Authentication

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh`

### Users

- `GET /api/users`
- `GET /api/users/me`

### Projects

- `GET /api/projects`
- `GET /api/projects/{id}`
- `POST /api/projects`
- `PUT /api/projects/{id}`
- `DELETE /api/projects/{id}`

### Tasks

- `GET /api/tasks`
- `POST /api/tasks`
- `PUT /api/tasks/{id}`
- `DELETE /api/tasks/{id}`

### Dashboard

- `GET /api/dashboard/summary`

## Validation and Security

- Strong password policy
- Duplicate email prevention
- Protected API dependencies
- JWT access and refresh tokens
- Django password hashing
- CORS support for frontend origin
- Relationship validation for project membership and task assignment
- Centralized validation and exception responses

## Railway Deployment

Deploy the backend and frontend as two separate Railway services from the same repository.

### Backend Service

Root directory:

- `backend`

Environment variables:

- `DATABASE_URL`
- `SECRET_KEY`
- `ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `REFRESH_TOKEN_EXPIRE_DAYS`
- `FRONTEND_URL`

Start behavior:

- Railway will use [backend/Procfile](/C:/Dev/Team%20Task%20Manager/backend/Procfile), which runs migrations and starts Gunicorn.

### Frontend Service

Root directory:

- `frontend`

Environment variables:

- `VITE_API_URL`

Build and start:

- Build command: `npm run build`
- Start command: `npm run start`

### Recommended Railway Setup

1. Create a PostgreSQL database service in Railway.
2. Create a backend service pointing at the `backend` directory.
3. Add the backend environment variables and use Railway's `DATABASE_URL`.
4. Create a frontend service pointing at the `frontend` directory.
5. Set `VITE_API_URL` to your backend public URL plus `/api`.
6. Set backend `FRONTEND_URL` to your frontend public URL.
7. Redeploy both services.

## Demo Data

The seed script at [backend/scripts/seed.py](/C:/Dev/Team%20Task%20Manager/backend/scripts/seed.py) creates:

- 1 admin user
- 3 member users
- 2 demo projects
- 3 demo tasks

## Screenshots

- Dashboard screenshot placeholder
- Projects page screenshot placeholder
- Tasks page screenshot placeholder
- Team page screenshot placeholder

## Notes for Production

- Replace the example `SECRET_KEY` with a long random secret.
- Keep CORS scoped to your deployed frontend URL.
- Use Railway-managed PostgreSQL for production.
- Seed data is for development only and should not be run in production environments.
