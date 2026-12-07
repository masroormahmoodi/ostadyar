from django.db import models
from django.conf import settings
from django.utils import timezone
from courses.models import Course

class Assignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assignments', verbose_name="درس")
    title = models.CharField(max_length=200, verbose_name="عنوان تکلیف")
    description = models.TextField(verbose_name="شرح تمرین")
    deadline = models.DateTimeField(verbose_name="مهلت ارسال")
    max_score = models.DecimalField(max_digits=5, decimal_places=2, default=20.00, verbose_name="سقف نمره")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_expired(self):
        return timezone.now() > self.deadline

    def __str__(self):
        return f"{self.title} ({self.course.title})"

class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='submissions/%Y/%m/', verbose_name="فایل پاسخ")
    submitted_at = models.DateTimeField(auto_now=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="نمره")
    feedback = models.TextField(blank=True, verbose_name="بازخورد استاد")

    class Meta:
        unique_together = ('assignment', 'student')

    @property
    def is_locked(self):
        return self.assignment.is_expired or (self.score is not None)