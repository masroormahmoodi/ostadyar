from django.contrib import admin
from .models import Course, Material, Announcement, ExamGrade, CourseMessage

admin.site.register(Course)
admin.site.register(Material)
admin.site.register(Announcement)
admin.site.register(ExamGrade)
admin.site.register(CourseMessage)