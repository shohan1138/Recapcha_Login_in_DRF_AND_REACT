# Frontend — React + Vite

The React frontend for the Animal CAPTCHA authentication system.

---

## Pages

| Route | File | Description |
|-------|------|-------------|
| `/register` | `Register.jsx` | Sign up form with name, email, password |
| `/verify-otp` | `VerifyOTP.jsx` | Enter 6-digit code from email |
| `/login` | `Login.jsx` | Email + password form |
| `/captcha` | `Captcha.jsx` | Animal image + answer input + timer |
| `/home` | `Home.jsx` | Protected page shown after full login |

---

## Folder structure

```
src/
├── api/
│   └── axios.js          ← Axios instance with base URL + JWT header
├── context/
│   └── AuthContext.jsx   ← Global login state, login/logout functions
├── components/
│   └── ProtectedRoute.jsx ← Redirects to /login if not authenticated
├── pages/
│   ├── Register.jsx
│   ├── VerifyOTP.jsx
│   ├── Login.jsx
│   ├── Captcha.jsx
│   └── Home.jsx
├── App.jsx               ← Route definitions
├── main.jsx              ← React entry point
└── index.css             ← All global styles
```

---

## Setup

```bash
npm install
npm run dev
```

Runs on [http://localhost:5173](http://localhost:5173)

Make sure the Django backend is running on `http://localhost:8000` first.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `react-router-dom` | Page routing |
| `axios` | HTTP requests to the DRF backend |

---

## Environment

The backend URL is set in `src/api/axios.js`:

```js
baseURL: 'http://localhost:8000/api'
```

Change this when deploying to production.
