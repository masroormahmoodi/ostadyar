from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.urls import reverse
from django.db.models import Avg
from .models import Course, Material, Announcement, ExamGrade, CourseMessage
from assignments.models import Submission
from live_class.models import Attendance

User = get_user_model()

def is_manager(user):
    return user.is_authenticated and (user.is_superuser or user.role == 'admin')

def get_managed_course(user, course_id):
    if is_manager(user):
        return get_object_or_404(Course, id=course_id)
    return get_object_or_404(Course, id=course_id, teacher=user)

@login_required
def manager_dashboard(request):
    if not is_manager(request.user):
        messages.error(request, 'شما دسترسی مدیریت کل ندارید.')
        return redirect('login')

    # ساخت کلاس جدید توسط مسئول کلاس‌ها (با انتخاب استاد)
    if request.method == 'POST' and request.POST.get('action') == 'create_course':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        teacher_id = request.POST.get('teacher_id')
        teacher = User.objects.filter(id=teacher_id, role='teacher').first()
        if title and teacher:
            Course.objects.create(title=title, description=description, teacher=teacher)
            messages.success(request, f'کلاس «{title}» برای استاد {teacher.full_name or teacher.username} ایجاد شد.')
        else:
            messages.error(request, 'لطفاً عنوان درس و استاد را انتخاب کنید.')
        return redirect('manager_dashboard')

    courses = Course.objects.select_related('teacher').prefetch_related('students').order_by('-created_at')
    teachers = User.objects.filter(role='teacher').order_by('-date_joined')
    students = User.objects.filter(role='student').order_by('-date_joined')

    # گزارش جامع نمرات تمام دانشجویان در تمام کلاس‌ها
    selected_course_id = request.GET.get('course_filter')
    grades_qs = ExamGrade.objects.select_related('course', 'student', 'course__teacher').order_by('-updated_at')
    if selected_course_id:
        grades_qs = grades_qs.filter(course_id=selected_course_id)

    all_grades = []
    for g in grades_qs:
        assign_avg = Submission.objects.filter(
            student=g.student,
            assignment__course=g.course,
            score__isnull=False
        ).aggregate(Avg('score'))['score__avg']
        all_grades.append({
            'grade': g,
            'assign_avg': round(float(assign_avg), 2) if assign_avg is not None else None,
        })

    active_tab = request.GET.get('tab', 'courses')

    return render(request, 'manager_dashboard.html', {
        'courses': courses,
        'teachers': teachers,
        'students': students,
        'all_grades': all_grades,
        'selected_course_id': selected_course_id,
        'active_tab': active_tab,
    })

@login_required
def manager_create_user(request):
    if not is_manager(request.user):
        return redirect('login')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        national_code = request.POST.get('national_code', '').strip()
        role = request.POST.get('role', 'student')

        if not full_name or not national_code:
            messages.error(request, 'نام و کد ملی الزامی است.')
        elif User.objects.filter(national_code=national_code).exists() or User.objects.filter(username=national_code).exists():
            messages.error(request, 'کاربری با این کد ملی قبلاً ثبت شده است.')
        else:
            user = User(
                username=national_code,
                full_name=full_name,
                national_code=national_code,
                role=role,
                is_active=True
            )
            user.set_unusable_password()
            if request.FILES.get('personal_photo'):
                user.personal_photo = request.FILES['personal_photo']
            if request.FILES.get('birth_certificate_photo'):
                user.birth_certificate_photo = request.FILES['birth_certificate_photo']
            user.save()
            messages.success(request, f'کاربر «{full_name}» با کد ملی {national_code} ثبت شد.')

    return redirect(f"{reverse('manager_dashboard')}?tab=users")

@login_required
def manager_toggle_user(request, user_id):
    if not is_manager(request.user):
        return redirect('login')
    if request.method == 'POST':
        target = get_object_or_404(User, id=user_id)
        if target != request.user and not target.is_superuser:
            target.is_active = not target.is_active
            target.save()
            status_text = 'فعال' if target.is_active else 'غیرفعال'
            messages.success(request, f'وضعیت حساب «{target.full_name or target.username}» به {status_text} تغییر کرد.')
    return redirect(f"{reverse('manager_dashboard')}?tab=users")

@login_required
def teacher_dashboard(request):
    if request.user.role != 'teacher':
        return redirect('login')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        if title:
            Course.objects.create(title=title, description=description, teacher=request.user)
            messages.success(request, 'کلاس جدید با موفقیت ساخته شد.')
            return redirect('teacher_dashboard')

    courses = Course.objects.filter(teacher=request.user).order_by('-created_at')
    return render(request, 'teacher_dashboard.html', {'courses': courses})

@login_required
def student_dashboard(request):
    if request.user.role != 'student':
        return redirect('login')

    courses = request.user.enrolled_courses.all().order_by('-created_at')
    course_grades = []
    all_course_avgs = []
    chart_labels = []
    chart_values = []

    for c in courses:
        assign_avg = Submission.objects.filter(
            student=request.user,
            assignment__course=c,
            score__isnull=False
        ).aggregate(Avg('score'))['score__avg']
        assign_avg = round(float(assign_avg), 2) if assign_avg is not None else None

        exam = ExamGrade.objects.filter(course=c, student=request.user).first()
        midterm = float(exam.midterm_score) if exam and exam.midterm_score is not None else None
        final = float(exam.final_score) if exam and exam.final_score is not None else None
        exam_total = float(exam.total_score) if exam and exam.total_score is not None else None

        parts = [v for v in [assign_avg, exam_total] if v is not None]
        course_avg = round(sum(parts) / len(parts), 2) if parts else None

        if course_avg is not None:
            all_course_avgs.append(course_avg)
            chart_labels.append(c.title)
            chart_values.append(course_avg)

        course_grades.append({
            'course': c,
            'assign_avg': assign_avg,
            'midterm': midterm,
            'final': final,
            'exam_total': exam_total,
            'course_avg': course_avg,
        })

    overall_avg = round(sum(all_course_avgs) / len(all_course_avgs), 2) if all_course_avgs else 'ثبت نشده'

    return render(request, 'student_dashboard.html', {
        'courses': courses,
        'course_grades': course_grades,
        'avg_score': overall_avg,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
    })

@login_required
def join_course(request):
    if request.method == 'POST' and request.user.role == 'student':
        code = request.POST.get('join_code', '').strip().upper()
        course = Course.objects.filter(join_code=code).first()
        if course:
            course.students.add(request.user)
            messages.success(request, f'با موفقیت عضو کلاس «{course.title}» شدید.')
        else:
            messages.error(request, 'کد دعوت وارد شده اشتباه است.')
    return redirect('student_dashboard')

@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    can_manage = (request.user == course.teacher) or is_manager(request.user)

    if not can_manage and request.user not in course.students.all():
        messages.error(request, 'شما به این کلاس دسترسی ندارید.')
        return redirect('login')

    active_session = course.live_sessions.filter(is_active=True).last()
    materials = course.materials.all().order_by('-uploaded_at')
    assignments = course.assignments.all().order_by('-created_at')
    announcements = course.announcements.all().order_by('-created_at')
    students = course.students.all()

    sessions_ordered = list(course.live_sessions.all().order_by('started_at'))
    att_lookup = {}
    for att in Attendance.objects.filter(session__course=course):
        att_lookup[(att.session_id, att.student_id)] = att.is_present

    attendance_matrix = []
    for st in students:
        cells = []
        p_count = 0
        a_count = 0
        for s in sessions_ordered:
            status = att_lookup.get((s.id, st.id))
            if status is True:
                p_count += 1
            elif status is False:
                a_count += 1
            cells.append({'session': s, 'status': status})
        attendance_matrix.append({
            'student': st,
            'cells': cells,
            'present_count': p_count,
            'absent_count': a_count,
        })

    my_attendance_row = next((row for row in attendance_matrix if row['student'].id == request.user.id), None)

    grades_map = {g.student_id: g for g in course.exam_grades.all()}
    exam_rows = [{'student': st, 'grade': grades_map.get(st.id)} for st in students]
    my_exam_grade = grades_map.get(request.user.id) if request.user.role == 'student' else None

    selected_chat_student = None
    chat_messages = []
    if not can_manage:
        chat_messages = course.messages.filter(student=request.user)
    else:
        chat_student_id = request.GET.get('chat_student')
        if chat_student_id:
            selected_chat_student = students.filter(id=chat_student_id).first()
        if not selected_chat_student and students.exists():
            selected_chat_student = students.first()
        if selected_chat_student:
            chat_messages = course.messages.filter(student=selected_chat_student)

    active_tab = request.GET.get('tab', 'main')

    return render(request, 'course_detail.html', {
        'course': course,
        'can_manage': can_manage,
        'active_session': active_session,
        'materials': materials,
        'assignments': assignments,
        'sessions_ordered': sessions_ordered,
        'attendance_matrix': attendance_matrix,
        'my_attendance_row': my_attendance_row,
        'announcements': announcements,
        'students': students,
        'students_count': students.count(),
        'exam_rows': exam_rows,
        'my_exam_grade': my_exam_grade,
        'selected_chat_student': selected_chat_student,
        'chat_messages': chat_messages,
        'active_tab': active_tab,
    })

@login_required
def upload_material(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST' and request.FILES.get('file'):
        Material.objects.create(
            course=course,
            title=request.POST.get('title', 'جزوه بدون عنوان'),
            file=request.FILES['file']
        )
        messages.success(request, 'جزوه با موفقیت بارگذاری شد.')
    return redirect('course_detail', course_id=course.id)

@login_required
def create_announcement(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        if title and content:
            Announcement.objects.create(course=course, title=title, content=content)
            messages.success(request, 'اعلان جدید روی تابلوی کلاس منتشر شد.')
    return redirect('course_detail', course_id=course.id)

@login_required
def delete_announcement(request, announcement_id):
    if is_manager(request.user):
        announcement = get_object_or_404(Announcement, id=announcement_id)
    else:
        announcement = get_object_or_404(Announcement, id=announcement_id, course__teacher=request.user)
    course_id = announcement.course.id
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, 'اعلان با موفقیت حذف شد.')
    return redirect('course_detail', course_id=course_id)

@login_required
def add_student_by_national_code(request, course_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        code = request.POST.get('national_code', '').strip()
        student = User.objects.filter(national_code=code, role='student').first()
        if student:
            if student in course.students.all():
                messages.warning(request, f'دانشجو «{student.full_name or student.username}» قبلاً عضو این کلاس بوده است.')
            else:
                course.students.add(student)
                messages.success(request, f'دانشجو «{student.full_name or student.username}» با موفقیت به کلاس اضافه شد.')
        else:
            messages.error(request, 'دانشجویی با این کد ملی در سامانه یافت نشد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=students")

@login_required
def remove_student(request, course_id, student_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        student = get_object_or_404(User, id=student_id, role='student')
        course.students.remove(student)
        messages.success(request, f'دانشجو «{student.full_name or student.username}» از کلاس حذف شد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=students")

@login_required
def delete_course(request, course_id):
    if not (request.user.role == 'teacher' or is_manager(request.user)):
        messages.error(request, 'شما اجازه حذف کلاس را ندارید.')
        return redirect('login')
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        title = course.title
        course.delete()
        messages.success(request, f'کلاس «{title}» با موفقیت حذف شد.')
        if is_manager(request.user):
            return redirect('manager_dashboard')
        return redirect('teacher_dashboard')
    return redirect('course_detail', course_id=course.id)

@login_required
def save_exam_grade(request, course_id, student_id):
    course = get_managed_course(request.user, course_id)
    if request.method == 'POST':
        student = get_object_or_404(course.students, id=student_id)
        midterm = request.POST.get('midterm_score', '').strip()
        final = request.POST.get('final_score', '').strip()

        ExamGrade.objects.update_or_create(
            course=course,
            student=student,
            defaults={
                'midterm_score': midterm if midterm != '' else None,
                'final_score': final if final != '' else None,
            }
        )
        messages.success(request, f'نمرات امتحانی {student.full_name or student.username} ذخیره شد.')
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=exams")

@login_required
def send_course_message(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    can_manage = (request.user == course.teacher) or is_manager(request.user)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if not text:
            return redirect(f"{reverse('course_detail', args=[course.id])}?tab=chat")

        if request.user.role == 'student' and request.user in course.students.all():
            target_student = request.user
        elif can_manage:
            target_student = get_object_or_404(course.students, id=request.POST.get('student_id'))
        else:
            return redirect('login')

        CourseMessage.objects.create(
            course=course,
            student=target_student,
            sender=request.user,
            text=text
        )
        return redirect(f"{reverse('course_detail', args=[course.id])}?tab=chat&chat_student={target_student.id}")
    return redirect(f"{reverse('course_detail', args=[course.id])}?tab=chat")