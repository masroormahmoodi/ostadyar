from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from courses.models import Course
from .models import LiveSession, Attendance

def is_manager(user):
    return user.is_authenticated and (user.is_superuser or user.role == 'admin')

def get_managed_course(user, course_id):
    if is_manager(user):
        return get_object_or_404(Course, id=course_id)
    return get_object_or_404(Course, id=course_id, teacher=user)

@login_required
def start_session(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        title = request.POST.get('title') or f'جلسه زنده {course.title}'
        meet_link = request.POST.get('meet_link', '').strip()

        if not meet_link:
            messages.error(request, 'لطفاً لینک گوگل میت را وارد کنید.')
            return redirect('course_detail', course_id=course.id)

        if not meet_link.startswith(('http://', 'https://')):
            meet_link = 'https://' + meet_link

        session = LiveSession.objects.create(course=course, title=title, meet_link=meet_link)
        return redirect('live_room', session_id=session.id)
    return redirect('course_detail', course_id=course.id)

@login_required
def live_room(request, session_id):
    session = get_object_or_404(LiveSession, id=session_id)
    return render(request, 'live_room.html', {'session': session})

@login_required
def ping_attendance(request, session_id):
    return JsonResponse({'status': 'manual_mode'})

@login_required
def end_session(request, session_id):
    session = get_object_or_404(LiveSession, id=session_id) if is_manager(request.user) else get_object_or_404(LiveSession, id=session_id, course__teacher=request.user)
    session.is_active = False
    session.ended_at = timezone.now()
    session.save()
    messages.success(request, 'جلسه پایان یافت. می‌توانید حضور و غیاب را در تب «حضور و غیاب» ثبت کنید.')
    return redirect(f"{reverse('course_detail', args=[session.course.id])}?tab=attendance")

@login_required
def create_attendance_session(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        if title:
            LiveSession.objects.create(course=course, title=title, is_active=False)
            messages.success(request, f'ستون جلسه «{title}» به جدول حضور و غیاب اضافه شد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=attendance")

@login_required
def save_all_attendance(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        sessions = course.live_sessions.all()
        students = course.students.all()
        for session in sessions:
            for student in students:
                key = f"att_{session.id}_{student.id}"
                is_present = key in request.POST
                Attendance.objects.update_or_create(
                    session=session,
                    student=student,
                    defaults={'is_present': is_present}
                )
        messages.success(request, 'جدول حضور و غیاب تمام جلسات با موفقیت ذخیره شد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=attendance")