import secrets
from django.db import models
from django.conf import settings

def generate_join_code():
    safe_chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return ''.join(secrets.choice(safe_chars) for _ in range(8))

class Course(models.Model):
    title = models.CharField(max_length=200, verbose_name="عنوان درس")
    description = models.TextField(blank=True, verbose_name="توضیحات")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='taught_courses',
        limit_choices_to={'role': 'teacher'},
        verbose_name="استاد"
    )
    students = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='enrolled_courses',
        blank=True,
        limit_choices_to={'role': 'student'},
        verbose_name="دانشجویان"
    )
    join_code = models.CharField(max_length=8, unique=True, default=generate_join_code, verbose_name="کد دعوت ۸ رقمی")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - کد: {self.join_code}"

class Material(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials', verbose_name="درس")
    title = models.CharField(max_length=200, verbose_name="عنوان جزوه/فایل")
    file = models.FileField(upload_to='materials/%Y/%m/', verbose_name="فایل")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Announcement(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='announcements', verbose_name="درس")
    title = models.CharField(max_length=200, verbose_name="عنوان اعلان")
    content = models.TextField(verbose_name="متن اعلان")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ انتشار")

    def __str__(self):
        return f"{self.title} ({self.course.title})"

class ExamGrade(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exam_grades', verbose_name="درس")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exam_grades', verbose_name="دانشجو")
    midterm_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="نمره میانترم")
    final_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="نمره پایانترم")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('course', 'student')

    @property
    def total_score(self):
        if self.midterm_score is None and self.final_score is None:
            return None
        return (self.midterm_score or 0) + (self.final_score or 0)

    def __str__(self):
        return f"{self.student} - {self.course.title}"


class CourseMessage(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='messages', verbose_name="درس")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_chat_threads', verbose_name="دانشجو")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_course_messages', verbose_name="فرستنده")
    text = models.TextField(verbose_name="متن پیام")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ارسال")

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender} در {self.course.title}"