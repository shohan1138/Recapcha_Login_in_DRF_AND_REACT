from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.conf import settings

from .models import CaptchaSession


class CaptchaView(APIView):
    """
    GET /api/captcha/
    Returns a captcha challenge: session id, animal image URL, and 4 name options.
    The correct answer is NOT included in the response.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        try:
            session = CaptchaSession.create_new()
        except ValueError as e:
            return Response({'detail': str(e)}, status=500)

        image_url = request.build_absolute_uri(session.animal.image.url)

        return Response({
            'captcha_id': session.id,
            'image_url': image_url,
            'options': session.options,           # list of 4 animal names (shuffled)
            'expires_in': 5 * 60,                 # seconds
        })
