# Animal CAPTCHA Auth — Backend (DRF)

## Setup

```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create your .env file
cp .env.example .env
# Edit .env and fill in your values (SECRET_KEY, Gmail credentials)

# 4. Run migrations
python manage.py migrate

# 5. Create a superuser (to access admin panel)
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

## Gmail SMTP Setup
1. Go to your Google Account → Security → 2-Step Verification (enable it)
2. Then go to App Passwords → generate a password for "Mail"
3. Put that 16-character password in .env as EMAIL_HOST_PASSWORD

## Adding Animal CAPTCHA Images
1. Go to http://localhost:8000/admin/
2. Log in with your superuser account
3. Click "Animal captchas" → "Add animal captcha"
4. Upload an image and set the correct_answer (e.g. "elephant")
5. Repeat for as many animals as you want

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| POST | /api/register/ | Register new user |
| POST | /api/verify-otp/ | Verify email OTP |
| POST | /api/resend-otp/ | Resend OTP |
| POST | /api/login/ | Login → get captcha |
| POST | /api/captcha/verify/ | Solve captcha → get JWT |
| GET  | /api/home/ | Protected home (needs Bearer token) |

## Request / Response Examples

### POST /api/register/
```json
{ "name": "Alice", "email": "alice@example.com", "password": "mypass123", "password2": "mypass123" }
```

### POST /api/verify-otp/
```json
{ "email": "alice@example.com", "code": "483920" }
```

### POST /api/login/
```json
{ "email": "alice@example.com", "password": "mypass123" }
// Returns: { "captcha_token": "uuid", "captcha_image": "http://...", "expires_in_seconds": 120 }
```

### POST /api/captcha/verify/
```json
{ "captcha_token": "uuid-from-login", "answer": "elephant" }
// Returns: { "access": "jwt...", "refresh": "jwt..." }
```
