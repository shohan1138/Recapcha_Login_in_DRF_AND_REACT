from django.urls import path
from .views import CaptchaView

urlpatterns = [
    path('', CaptchaView.as_view(), name='captcha'),
]
