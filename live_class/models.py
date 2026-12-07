import uuid
from django.db import models
from django.conf import settings
from courses.models import Course

class LiveSession(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='live_sessions', verbose_name="درس")
    title = models.CharField(max_length=200, verbose_name="عنوان جلسه")
    room_name = models.CharField(max_length=100, unique=True, blank=True, verbose_name="شناسه جلسه")
    meet_link = models.URLField(max_length=300, blank=True, null=True, verbose_name="لینک گوگل میت")
    started_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان شروع")
    ended_at = models.DateTimeField(null=True, blank=True, verbose_name="زمان پایان")
    is_active = models.BooleanField(default=True, verbose_name="در حال برگزاری")

    def save(self, *args, **kwargs):
        if not self.room_name:
            self.room_name = f"Ostadyar-{uuid.uuid4().hex[:10]}"
        super().save(*args, **kwargs)

    @property
    def duration_seconds(self):
        if self.ended_at and self.started_at:
            return max((self.ended_at - self.started_at).total_seconds(), 1)
        return 0

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Attendance(models.Model):
    session = models.ForeignKey(LiveSession, on_delete=models.CASCADE, related_name='attendances')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)
    total_seconds = models.PositiveIntegerField(default=0, verbose_name="مجموع ثانیه حضور")
    is_present = models.BooleanField(default=False, verbose_name="وضعیت حضور (حداقل ۷۰٪)")

    class Meta:
        unique_together = ('session', 'student')

    def evaluate_presence(self):
        session_duration = self.session.duration_seconds
        if session_duration > 0:
            ratio = self.total_seconds / session_duration
            self.is_present = ratio >= 0.70
            self.save()