# Ticketing System

A full-stack ticketing system with **Vue.js 3** (frontend), **Django 4.x + DRF** (backend), and **PostgreSQL**, using **session-based authentication** (no JWT).

## Tech Stack

| Layer | Technologies |
|-------|--------------|
| Frontend | Vue 3 (Composition API), Vue Router, Pinia, Axios, Tailwind CSS, Vue Toastification, date-fns |
| Backend | Django 4.x, Django REST Framework, django-cors-headers, django-environ, django-filter, django-guardian |
| Database | PostgreSQL |
| Auth | Session-based (Django sessions, CSRF protection) |

## Project Structure

```
ticketing-system/
├── backend/          # Django project
│   ├── config/       # Settings, URLs
│   ├── accounts/     # User model, auth API
│   ├── tickets/      # Categories, tickets, history, dashboard
│   ├── manage.py
│   └── requirements.txt
├── frontend/         # Vue 3 + Vite
│   ├── src/
│   │   ├── api/      # Axios client, auth, users, categories, tickets
│   │   ├── components/
│   │   ├── layouts/
│   │   ├── router/
│   │   ├── stores/   # Pinia: auth, tickets, users, categories
│   │   └── views/
│   └── package.json
├── README.md
└── DEPLOYMENT.md     # Render + Vercel deployment
```

## Local Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL

### Backend

```bash
cd ticketing-system/backend
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file (see `.env.example`):

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=postgres://postgres:postgres@localhost:5432/ticketing_db
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
SESSION_COOKIE_SECURE=False
CSRF_COOKIE_SECURE=False
CSRF_TRUSTED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Create DB and run migrations:

```bash
createdb ticketing_db   # or via pgAdmin
python manage.py migrate
python manage.py seed_data   # demo users and tickets
python manage.py runserver
```

Backend runs at **http://localhost:8000**.

### Frontend

```bash
cd ticketing-system/frontend
npm install
npm run dev
```

Frontend runs at **http://localhost:5173** and proxies `/api` to the backend.

## Environment Variables

### Backend (`.env`)

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `True` / `False` |
| `ALLOWED_HOSTS` | Comma-separated hosts |
| `DATABASE_URL` | PostgreSQL URL |
| `CORS_ALLOWED_ORIGINS` | Frontend origin(s) |
| `CSRF_TRUSTED_ORIGINS` | Same as CORS for CSRF |
| `SESSION_COOKIE_SECURE` | `True` in production (HTTPS) |
| `CSRF_COOKIE_SECURE` | `True` in production |

### Frontend (`.env`)

| Variable | Description |
|----------|-------------|
| `VITE_API_BASE_URL` | Backend API base (default `/api` for dev proxy) |

## Demo Credentials (after `seed_data`)

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Support | support1 | support123 |
| Support | support2 | support123 |
| User | user1 … user5 | user123 |

## API Summary

- **Auth**: `POST /api/auth/login/`, `POST /api/auth/logout/`, `POST /api/auth/register/`, `GET /api/auth/user/`
- **CSRF**: `GET /api/csrf/` (sets cookie)
- **Users** (Admin): `GET /api/users/`, `POST /api/users/create-support/`, `PATCH /api/users/{id}/toggle-active/`
- **Categories** (Admin): `GET/POST /api/categories/`, `PATCH/DELETE /api/categories/{id}/`
- **Tickets**: `GET/POST /api/tickets/`, `GET/PATCH/DELETE /api/tickets/{id}/`, `PATCH /api/tickets/{id}/status/`, `PATCH /api/tickets/{id}/assign/`, `PATCH /api/tickets/{id}/category/`, `GET /api/tickets/{id}/history/`, `GET /api/tickets/stats/`
- **Dashboard**: `GET /api/dashboard/user/`, `GET /api/dashboard/support/`, `GET /api/dashboard/admin/`

Permissions: **User** (own tickets, create), **Support** (assigned tickets, update status), **Admin** (full access).

## Requirements compliance (User stories)

The system implements the following user stories and acceptance criteria.

### 1. Authentication & user management

| Story | Implementation |
|-------|-----------------|
| **US1: User registration** | Register form: username, email, password. Role is fixed to "User"; no role selection. Email uniqueness enforced in backend. Passwords hashed (Django). Success toast; validation errors shown. |
| **US2: Admin creates support agents** | Admin-only: Create Support users via "Manage users" → create support. Role = Support; support agents cannot self-register. Admin can activate/deactivate via toggle; 403 for non-admin. |
| **US3: User login** | Login accepts **email or username** and password. Credentials validated; on success user is logged in (session) and redirected by role (User → `/dashboard`, Support → `/support`, Admin → `/admin`). Invalid login shows error. All app routes except login/register require authentication. |

*Note: The app uses **session-based authentication** (cookies, CSRF) rather than JWT. Sessions are secure and suitable for same-origin or configured CORS deployment.*

### 2. Ticket management

| Story | Implementation |
|-------|-----------------|
| **US4: Create ticket (User only)** | User form: title, description, priority (Low/Medium/High). No category, assign, or status. Status defaults to Open; category null; ticket linked to current user; appears on user dashboard. |
| **US5: Admin categorizes ticket** | Only Admin can set/update ticket category (ticket detail → Category). Categories (e.g. Hardware, Software) managed under Admin → Manage categories. |
| **US6: Admin assigns ticket** | Admin selects support agent in ticket detail and assigns. Ticket shows assigned agent; only assigned agent sees it in their dashboard. |
| **US7: View my tickets (User)** | User sees only own tickets: title, priority, status, created date, assigned agent if any. User cannot change status or category. |
| **US8: Support view assigned** | Support sees only tickets assigned to them; can update status (Open / In Progress / Resolved). Cannot categorize or reassign. |
| **US9: Admin view all** | Admin sees all tickets; can filter by status, priority, category, assigned agent; can assign and categorize. |

### 3. Dashboards

| Dashboard | Shows |
|-----------|--------|
| **User** | Total, Open, In Progress, Resolved counts; list of user’s tickets; quick actions (new ticket, view all). |
| **Support** | Assigned ticket counts by status; quick link to assigned tickets; status update on ticket detail. |
| **Admin** | Total tickets; by status (open, in progress, resolved); by priority (Low, Medium, High); by category (and uncategorized); unassigned count; agent workload table; links to all tickets, users, categories. |

## Deployment

See **[DEPLOYMENT.md](./DEPLOYMENT.md)** for:

- **Render**: Backend + PostgreSQL (build command, env vars, release command)
- **Vercel**: Frontend (build, `VITE_API_BASE_URL`, CORS/cookie notes)
- Environment variable templates and post-deploy steps

## Testing

### Backend

```bash
cd backend
python manage.py test
```

### Frontend

Optional: add Vitest and run component/API tests (see frontend docs).

## Security

- Passwords hashed with Django’s default hashers
- CSRF protection on state-changing requests; frontend sends `X-CSRFToken` and uses credentials
- Session cookies: HttpOnly, configurable SameSite/Secure
- CORS restricted to allowed origins
- Input validation and ORM to avoid SQL injection
- Vue’s templating mitigates XSS

## License

MIT.
