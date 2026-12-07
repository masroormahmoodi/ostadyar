from django.urls import path
from . import views

urlpatterns = [
    path('create/<int:course_id>/', views.create_assignment, name='create_assignment'),
    path('deadline/<int:assignment_id>/', views.update_deadline, name='update_deadline'),
    path('submit/<int:assignment_id>/', views.submit_assignment, name='submit_assignment'),
    path('grade/<int:submission_id>/', views.grade_submission, name='grade_submission'),
]