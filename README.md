# Animal CAPTCHA Authentication System

A full-stack web application with a custom animal image CAPTCHA as the login verification step — no third-party CAPTCHA service, no AI required.

Built with **Django REST Framework** (backend) and **React + Vite** (frontend).

---

## What it does

Users go through a 4-step authentication flow:

```
Register → Verify Email (OTP) → Login → Solve Animal CAPTCHA → Home
```

1. **Register** — enter name, email, password
2. **OTP verification** — a 6-digit code is sent to the email via Gmail SMTP
3. **Login** — enter credentials, receive a random animal image
4. **Animal CAPTCHA** — type the name of the animal shown (2 minute timer)
5. **Home** — protected page, only accessible after passing all steps

---

## Project structure

```
recapcha/
├── backend/        ← Django REST Framework API
│   ├── accounts/   ← models, views, serializers, utils
│   ├── config/     ← settings, urls
│   └── manage.py
├── frontend/       ← React + Vite
│   └── src/
│       ├── api/        ← axios instance
│       ├── context/    ← AuthContext (JWT state)
│       ├── components/ ← ProtectedRoute
│       └── pages/      ← Register, VerifyOTP, Login, Captcha, Home
├── .gitignore
└── README.md
```

---

## Tech stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Django 4.2, Django REST Framework |
| Auth tokens | SimpleJWT (access + refresh tokens) |
| Email | Gmail SMTP |
| Frontend | React 18, Vite |
| HTTP client | Axios |
| Routing | React Router v6 |

---

## How to run locally

### Prerequisites
- Python 3.10+
- Node.js 18+
- A Gmail account with App Password enabled

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/recapcha.git
cd recapcha
```

### 2. Start the backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

See [backend/README.md](./backend/README.md) for Gmail setup and adding animal images.

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

---

## Key design decisions

**Why a custom animal CAPTCHA instead of reCAPTCHA?**
Standard CAPTCHAs rely on Google's service. This project builds the concept from scratch — a pre-labeled image database on the server, a one-time session token, and a simple string comparison. No external API calls, no ML model needed.

**Why two tokens?**
After the password check, the server issues a short-lived `captcha_token` (2 minutes, single use) instead of the real JWT. The JWT is only issued after the CAPTCHA is solved. This means a stolen password alone is not enough to log in.

**Why OTP verification on registration?**
Prevents fake accounts with made-up emails. The user proves they own the email before the account becomes usable.

---

## API overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/register/` | Create account, send OTP |
| POST | `/api/verify-otp/` | Verify 6-digit OTP |
| POST | `/api/resend-otp/` | Resend OTP to email |
| POST | `/api/login/` | Check credentials → return captcha |
| POST | `/api/captcha/verify/` | Check answer → return JWT |
| GET | `/api/home/` | Protected route (requires Bearer token) |

---

## Screenshots

> Register → OTP → Login → CAPTCHA → Home

*(Add screenshots here after deploying)*

---

## Author

**Shohanur Rahman**  
Built as part of an internship project.
