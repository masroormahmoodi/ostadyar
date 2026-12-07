from django.contrib.auth.backends import BaseBackend
from django.db.models import Q
from .models import CustomUser

class LoginCodeBackend(BaseBackend):
    def authenticate(self, request, login_code=None):
        if not login_code:
            return None
        code = login_code.strip().upper()
        try:
            return CustomUser.objects.get(
                Q(national_code=code) | Q(login_code=code),
                is_active=True
            )
        except CustomUser.DoesNotExist:
            return None

    def get_user(self, user_id):
        try:
            return CustomUser.objects.get(pk=user_id)
        except CustomUser.DoesNotExist:
            return None