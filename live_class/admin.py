from django.contrib import admin
from .models import LiveSession, Attendance

admin.site.register(LiveSession)
admin.site.register(Attendance)