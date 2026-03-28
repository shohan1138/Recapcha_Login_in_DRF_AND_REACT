from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.conf import settings

from .serializers import (
    RegisterSerializer, VerifyOTPSerializer,
    LoginSerializer, UserProfileSerializer
)
from .models import OTP
from captcha.models import CaptchaSession

User = get_user_model()


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        otp = OTP.generate_for_user(user)

        # Send OTP email
        send_mail(
            subject='Your verification code',
            message=f'Your one-time code is: {otp.code}\nIt expires in {settings.OTP_EXPIRY_MINUTES} minutes.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return Response(
            {'detail': f'Account created. Verification code sent to {user.email}.'},
            status=status.HTTP_201_CREATED
        )


class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email = serializer.validated_data['email']
        code = serializer.validated_data['code']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        otp = OTP.objects.filter(user=user, code=code, is_used=False).first()

        if not otp or not otp.is_valid():
            return Response(
                {'detail': 'Invalid or expired code.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        otp.is_used = True
        otp.save()
        user.is_email_verified = True
        user.save()

        return Response({'detail': 'Email verified. You can now log in.'})


class ResendOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        try:
            user = User.objects.get(email=email, is_email_verified=False)
        except User.DoesNotExist:
            return Response({'detail': 'No unverified account with that email.'}, status=404)

        otp = OTP.generate_for_user(user)
        send_mail(
            subject='Your new verification code',
            message=f'Your new code is: {otp.code}\nExpires in {settings.OTP_EXPIRY_MINUTES} minutes.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
        )
        return Response({'detail': 'New code sent.'})


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data

        # Authenticate user
        try:
            user = User.objects.get(email=data['email'])
        except User.DoesNotExist:
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.check_password(data['password']):
            return Response({'detail': 'Invalid credentials.'}, status=status.HTTP_401_UNAUTHORIZED)

        if not user.is_email_verified:
            return Response(
                {'detail': 'Please verify your email before logging in.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Verify captcha
        try:
            session = CaptchaSession.objects.get(id=data['captcha_id'])
        except CaptchaSession.DoesNotExist:
            return Response({'detail': 'Invalid captcha session.'}, status=status.HTTP_400_BAD_REQUEST)

        if not session.verify(data['captcha_answer']):
            return Response({'detail': 'Wrong animal. Please try again.'}, status=status.HTTP_400_BAD_REQUEST)

        # All good — issue JWT
        tokens = get_tokens_for_user(user)
        return Response({
            'detail': 'Login successful.',
            'user': UserProfileSerializer(user).data,
            **tokens,
        })


class HomeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'message': f'Welcome back, {request.user.name}!',
            'user': UserProfileSerializer(request.user).data,
        })
