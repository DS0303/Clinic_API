import time
import hmac
import hashlib

from django.contrib.auth import get_user_model
from django.utils.encoding import force_bytes
from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions
from rest_framework.authtoken.models import Token

ALLOWED_TIME_DRIFT = 30


class HMACTokenAuthentication(BaseAuthentication):

    def authenticate(self, request):
        username = request.headers.get("X-Username")
        timestamp = request.headers.get("X-Timestamp")
        signature = request.headers.get("X-Signature")

        if not (username and timestamp and signature):
            return None

        try:
            ts_int = int(timestamp)
        except (TypeError, ValueError):
            raise exceptions.AuthenticationFailed("Неверный заголовок X-Timestamp")

        now = int(time.time())
        if abs(now - ts_int) > ALLOWED_TIME_DRIFT:
            raise exceptions.AuthenticationFailed("Время вышло за допустимый диапазон")

        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise exceptions.AuthenticationFailed("Недействительный пользователь")

        try:
            token = Token.objects.get(user=user)
        except Token.DoesNotExist:
            raise exceptions.AuthenticationFailed("Токен не найден для пользователя")

        raw_body = request.body or b""

        msg = force_bytes(str(ts_int) + "\n") + raw_body

        expected = hmac.new(force_bytes(token.key), msg, hashlib.sha256).hexdigest()

        if not hmac.compare_digest(expected, signature):
            raise exceptions.AuthenticationFailed("Неверная подпись")

        return (user, token)
