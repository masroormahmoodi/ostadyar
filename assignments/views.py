from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from courses.models import Course
from .models import Assignment, Submission

def is_manager(user):
    return user.is_authenticated and (user.is_superuser or user.role == 'admin')

@login_required
def create_assignment(request, course_id):
    course = get_object_or_404(Course, id=course_id) if is_manager(request.user) else get_object_or_404(Course, id=course_id, teacher=request.user)
    if request.method == 'POST':
        Assignment.objects.create(
            course=course,
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            deadline=request.POST.get('deadline'),
            max_score=request.POST.get('max_score', 20)
        )
        messages.success(request, 'تکلیف جدید تعریف شد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=assignments")

@login_required
def update_deadline(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id) if is_manager(request.user) else get_object_or_404(Assignment, id=assignment_id, course__teacher=request.user)
    if request.method == 'POST':
        new_deadline = request.POST.get('deadline')
        if new_deadline:
            assignment.deadline = new_deadline
            assignment.save()
            messages.success(request, f'مهلت ارسال تکلیف «{assignment.title}» با موفقیت تغییر کرد.')
    return redirect(f"{reverse('course_detail', args=[assignment.course.id])}?tab=assignments")

@login_required
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)
    if request.method == 'POST' and request.user.role == 'student' and request.FILES.get('file'):
        existing = Submission.objects.filter(assignment=assignment, student=request.user).first()
        if assignment.is_expired or (existing and existing.is_locked):
            messages.error(request, 'مهلت ارسال تمام شده یا نمره ثبت شده است.')
            return redirect(f"{reverse('course_detail', args=[assignment.course.id])}?tab=assignments")

        Submission.objects.update_or_create(
            assignment=assignment,
            student=request.user,
            defaults={'file': request.FILES['file']}
        )
        messages.success(request, 'پاسخ تکلیف با موفقیت ارسال شد.')
    return redirect(f"{reverse('course_detail', args=[assignment.course.id])}?tab=assignments")

@login_required
def grade_submission(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id) if is_manager(request.user) else get_object_or_404(Submission, id=submission_id, assignment__course__teacher=request.user)
    if request.method == 'POST':
        score = request.POST.get('score')
        feedback = request.POST.get('feedback', '')
        if score != '':
            submission.score = score
            submission.feedback = feedback
            submission.save()
            messages.success(request, f'نمره {submission.student.full_name or submission.student.username} ثبت/ویرایش شد.')
    return redirect(f"{reverse('course_detail', args=[submission.assignment.course.id])}?tab=assignments")