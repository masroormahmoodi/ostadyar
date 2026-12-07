from django.urls import path
from . import views

urlpatterns = [
    path('start/<int:course_id>/', views.start_session, name='start_session'),
    path('room/<int:session_id>/', views.live_room, name='live_room'),
    path('ping/<int:session_id>/', views.ping_attendance, name='ping_attendance'),
    path('end/<int:session_id>/', views.end_session, name='end_session'),
    path('attendance/create/<int:course_id>/', views.create_attendance_session, name='create_attendance_session'),
    path('attendance/save-all/<int:course_id>/', views.save_all_attendance, name='save_all_attendance'),
]