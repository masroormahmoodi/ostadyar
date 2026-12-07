from django.urls import path
from . import views

urlpatterns = [
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
    path('manager/create-user/', views.manager_create_user, name='manager_create_user'),
    path('manager/toggle-user/<int:user_id>/', views.manager_toggle_user, name='manager_toggle_user'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('join/', views.join_course, name='join_course'),
    path('<int:course_id>/', views.course_detail, name='course_detail'),
    path('<int:course_id>/delete/', views.delete_course, name='delete_course'),
    path('<int:course_id>/upload/', views.upload_material, name='upload_material'),
    path('<int:course_id>/announcement/create/', views.create_announcement, name='create_announcement'),
    path('announcement/<int:announcement_id>/delete/', views.delete_announcement, name='delete_announcement'),
    path('<int:course_id>/add-student/', views.add_student_by_national_code, name='add_student_by_national_code'),
    path('<int:course_id>/remove-student/<int:student_id>/', views.remove_student, name='remove_student'),
    path('<int:course_id>/exam-grade/<int:student_id>/', views.save_exam_grade, name='save_exam_grade'),
    path('<int:course_id>/chat/send/', views.send_course_message, name='send_course_message'),
]