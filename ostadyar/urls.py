from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('', lambda request: redirect('login')),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('courses/', include('courses.urls')),
    path('live/', include('live_class.urls')),
    path('assignments/', include('assignments.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)