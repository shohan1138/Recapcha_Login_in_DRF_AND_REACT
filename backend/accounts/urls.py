from django.urls import path
from .views import (
    RegisterView,
    VerifyOTPView,
    ResendOTPView,
    LoginView,
    VerifyCaptchaView,
    HomeView,
)

urlpatterns = [
    path('register/',          RegisterView.as_view(),       name='register'),
    path('verify-otp/',        VerifyOTPView.as_view(),      name='verify-otp'),
    path('resend-otp/',        ResendOTPView.as_view(),      name='resend-otp'),
    path('login/',             LoginView.as_view(),          name='login'),
    path('captcha/verify/',    VerifyCaptchaView.as_view(),  name='captcha-verify'),
    path('home/',              HomeView.as_view(),           name='home'),
]
