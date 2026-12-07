from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'full_name', 'role', 'national_code', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('username', 'full_name', 'national_code')

    fieldsets = UserAdmin.fieldsets + (
        ('اطلاعات و مدارک استادیار', {
            'fields': ('role', 'full_name', 'national_code', 'login_code', 'personal_photo', 'birth_certificate_photo')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('اطلاعات و مدارک استادیار', {
            'fields': ('role', 'full_name', 'national_code', 'personal_photo', 'birth_certificate_photo')
        }),
    )