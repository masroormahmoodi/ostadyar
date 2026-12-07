import secrets
from django.contrib.auth.models import AbstractUser
from django.db import models

def generate_safe_code(prefix, length=6):
    safe_chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    random_part = ''.join(secrets.choice(safe_chars) for _ in range(length))
    return f"{prefix}-{random_part}"

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'مدیر اصلی'),
        ('teacher', 'استاد'),
        ('student', 'دانشجو'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student', verbose_name="نقش")
    full_name = models.CharField(max_length=150, verbose_name="نام و نام خانوادگی")
    national_code = models.CharField(max_length=10, unique=True, blank=True, null=True, verbose_name="کد ملی (کد ورود)")
    login_code = models.CharField(max_length=15, unique=True, blank=True, null=True, verbose_name="کد سیستمی")
    personal_photo = models.ImageField(upload_to='users/personal_photos/', blank=True, null=True, verbose_name="عکس پرسنلی")
    birth_certificate_photo = models.ImageField(upload_to='users/birth_certificates/', blank=True, null=True, verbose_name="عکس شناسنامه")

    def save(self, *args, **kwargs):
        if self.national_code == '':
            self.national_code = None
        if not self.login_code:
            if self.role == 'teacher':
                self.login_code = self._create_unique_code('TCH')
            elif self.role == 'student':
                self.login_code = self._create_unique_code('STD')
        super().save(*args, **kwargs)

    def _create_unique_code(self, prefix):
        while True:
            code = generate_safe_code(prefix, 6)
            if not CustomUser.objects.filter(login_code=code).exists():
                return code

    def __str__(self):
        return f"{self.full_name or self.username} ({self.national_code or self.login_code or 'Admin'})"