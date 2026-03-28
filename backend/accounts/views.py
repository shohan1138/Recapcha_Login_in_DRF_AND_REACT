import random
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, OTPRecord, AnimalCaptcha, CaptchaSession
from .serializers import (
    RegisterSerializer,
    VerifyOTPSerializer,
    LoginSerializer,
    VerifyCaptchaSerializer,
)
from .utils import generate_otp, send_otp_email


# ── Helper ───────────────────────────────────────────────────
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


# ── Register ─────────────────────────────────────────────────
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()

        # Invalidate any old unused OTPs for this user
        OTPRecord.objects.filter(user=user, is_used=False).update(is_used=True)

        # Create new OTP
        otp_code = generate_otp()
        expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
        OTPRecord.objects.create(user=user, code=otp_code, expires_at=expires_at)

        # Send OTP email
        try:
            send_otp_email(user.email, otp_code)
        except Exception as e:
            # Don't fail registration if email fails — log it
            print(f"[EMAIL ERROR] {e}")

        return Response(
            {'message': f'Registration successful. OTP sent to {user.email}.'},
            status=status.HTTP_201_CREATED,
        )


# ── Verify OTP ───────────────────────────────────────────────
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
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        # Get the latest valid OTP for this user
        otp = (
            OTPRecord.objects
            .filter(user=user, code=code, is_used=False)
            .order_by('-created_at')
            .first()
        )

        if not otp or not otp.is_valid():
            return Response(
                {'error': 'Invalid or expired OTP.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        otp.is_used = True
        otp.save()

        user.is_verified = True
        user.save()

        return Response({'message': 'Email verified successfully. You can now log in.'})


# ── Resend OTP ───────────────────────────────────────────────
class ResendOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

        if user.is_verified:
            return Response({'message': 'Email already verified.'})

        OTPRecord.objects.filter(user=user, is_used=False).update(is_used=True)

        otp_code = generate_otp()
        expires_at = timezone.now() + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)
        OTPRecord.objects.create(user=user, code=otp_code, expires_at=expires_at)

        try:
            send_otp_email(user.email, otp_code)
        except Exception as e:
            print(f"[EMAIL ERROR] {e}")

        return Response({'message': 'New OTP sent.'})


# ── Login (credentials check → issue captcha session) ────────
class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.validated_data['user']

        # Pick a random active animal for the CAPTCHA
        animals = AnimalCaptcha.objects.filter(is_active=True)
        if not animals.exists():
            return Response(
                {'error': 'No CAPTCHA animals configured. Contact admin.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        animal = random.choice(animals)
        expires_at = timezone.now() + timedelta(minutes=settings.CAPTCHA_SESSION_EXPIRY_MINUTES)

        session = CaptchaSession.objects.create(
            user=user,
            animal=animal,
            expires_at=expires_at,
        )

        return Response({
            'captcha_token': str(session.token),
            'captcha_image': request.build_absolute_uri(animal.image.url),
            'expires_in_seconds': settings.CAPTCHA_SESSION_EXPIRY_MINUTES * 60,
        })


# ── Verify CAPTCHA → issue JWT ────────────────────────────────
class VerifyCaptchaView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyCaptchaSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        token = serializer.validated_data['captcha_token']
        answer = serializer.validated_data['answer'].strip().lower()

        try:
            session = CaptchaSession.objects.select_related('animal', 'user').get(token=token)
        except CaptchaSession.DoesNotExist:
            return Response({'error': 'Invalid captcha token.'}, status=status.HTTP_400_BAD_REQUEST)

        if not session.is_valid():
            return Response(
                {'error': 'CAPTCHA session expired or already used. Please log in again.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        correct = session.animal.correct_answer.strip().lower()

        if answer != correct:
            return Response(
                {'error': 'Wrong answer. Please try again.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Mark session as used
        session.is_used = True
        session.save()

        # Issue JWT tokens
        tokens = get_tokens_for_user(session.user)

        return Response({
            'message': 'Login successful.',
            'access': tokens['access'],
            'refresh': tokens['refresh'],
        })


# ── Protected Home (example) ─────────────────────────────────
class HomeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            'message': f'Welcome, {request.user.name}!',
            'email': request.user.email,
        })
