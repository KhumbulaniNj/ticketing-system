# Deployment Guide: Render (Backend + PostgreSQL) + Vercel (Frontend)

## Overview

- **Backend**: Django on Render (Web Service) with PostgreSQL (Render PostgreSQL).
- **Frontend**: Vue.js on Vercel (static build).

Session cookies and CSRF must be configured for cross-origin (frontend domain ≠ backend domain).

---

## 1. Backend on Render

### 1.1 Create PostgreSQL database

1. Go to [Render Dashboard](https://dashboard.render.com) → New → PostgreSQL.
2. Name: `ticketing-db`, Region: choose nearest.
3. Create. Note the **Internal Database URL** (or use the one Render provides for the web service).

### 1.2 Create Web Service (Django)

1. New → Web Service.
2. Connect your repo; root directory: **`ticketing-system/backend`** (or where `manage.py` lives).
3. **Build settings**
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput --clear || true`
   - **Start Command**: `gunicorn config.wsgi:application`
   - **Release Command** (if available): `python manage.py migrate --noinput`

4. **Environment variables** (add in Render dashboard):

   | Key | Value |
   |-----|--------|
   | `PYTHON_VERSION` | `3.11` |
   | `SECRET_KEY` | (generate a long random string) |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `ticketing-backend.onrender.com` (your Render service hostname) |
   | `DATABASE_URL` | (from Render PostgreSQL: Internal Database URL) |
   | `CORS_ALLOWED_ORIGINS` | `https://your-frontend.vercel.app` (no trailing slash) |
   | `CSRF_TRUSTED_ORIGINS` | `https://your-frontend.vercel.app` |
   | `SESSION_COOKIE_SECURE` | `True` |
   | `CSRF_COOKIE_SECURE` | `True` |
   | `SECURE_SSL_REDIRECT` | `True` |

5. **Optional**: Session cookie for cross-site:
   - Add env: `SESSION_COOKIE_SAMESITE` = `None` (only if frontend is on a different domain and you need cookies there; requires HTTPS and `Secure`).

6. Deploy. After first deploy, run seed (one-time) via Render Shell or locally against production DB:
   - `python manage.py seed_data`

---

## 2. Frontend on Vercel

### 2.1 Deploy

1. Go to [Vercel](https://vercel.com) → Add New → Project.
2. Import your repo.
3. **Root Directory**: set to **`ticketing-system/frontend`** (or your frontend folder).
4. **Build settings** (usually auto-detected for Vite):
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **Install Command**: `npm install`

### 2.2 Environment variables

In Vercel → Project → Settings → Environment Variables add:

| Key | Value | Environment |
|-----|--------|-------------|
| `VITE_API_BASE_URL` | `https://ticketing-backend.onrender.com/api` | Production (and Preview if needed) |

Use your actual Render backend URL (no trailing slash; `/api` is the path your frontend will call).

### 2.3 CORS / cookies

- Backend **CORS**: `CORS_ALLOWED_ORIGINS` must include your Vercel URL, e.g. `https://your-app.vercel.app`.
- Backend **CSRF**: `CSRF_TRUSTED_ORIGINS` must include the same Vercel URL.
- Session cookies (cross-origin): For frontend and backend on different domains, set on Render:
  - `SESSION_COOKIE_SAMESITE` = `None`
  - `CSRF_COOKIE_SAMESITE` = `None`
  Both require HTTPS (`SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE` = `True`). The frontend already uses `withCredentials: true` for Axios.

---

## 3. Build commands summary

| App | Build command | Start / output |
|-----|----------------|----------------|
| Backend (Render) | `pip install -r requirements.txt && python manage.py collectstatic --noinput --clear \|\| true` | `gunicorn config.wsgi:application` |
| Frontend (Vercel) | `npm run build` | Output: `dist` |

---

## 4. Environment variables template

### Backend (Render)

```env
SECRET_KEY=<generate-a-secret-key>
DEBUG=False
ALLOWED_HOSTS=ticketing-backend.onrender.com
DATABASE_URL=<from Render PostgreSQL>
CORS_ALLOWED_ORIGINS=https://your-app.vercel.app
CSRF_TRUSTED_ORIGINS=https://your-app.vercel.app
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
```

### Frontend (Vercel)

```env
VITE_API_BASE_URL=https://ticketing-backend.onrender.com/api
```

---

## 5. Post-deploy

1. **Seed data**: Run `python manage.py seed_data` once (Render Shell or one-off job) to create demo users and tickets.
2. **Admin**: Create a superuser if needed: `python manage.py createsuperuser`.
3. **HTTPS**: Ensure both Render and Vercel use HTTPS so secure cookies work.
