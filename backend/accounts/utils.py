import random
import string
from django.core.mail import send_mail
from django.conf import settings


def generate_otp(length=6):
    """Generate a random numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))


def send_otp_email(user_email, otp_code):
    """Send OTP code to the user's email via Gmail SMTP."""
    subject = 'Your verification code'
    message = (
        f'Hi,\n\n'
        f'Your one-time verification code is: {otp_code}\n\n'
        f'This code expires in {settings.OTP_EXPIRY_MINUTES} minutes.\n\n'
        f'If you did not request this, please ignore this email.\n'
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user_email],
        fail_silently=False,
    )
