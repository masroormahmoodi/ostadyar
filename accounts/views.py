from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == 'POST':
        code = request.POST.get('login_code', '').strip().upper()
        user = authenticate(request, login_code=code)
        if user is not None:
            login(request, user)
            return redirect_by_role(user)
        messages.error(request, 'کد ملی یا کد ورود نامعتبر است.')

    return render(request, 'login.html')

def redirect_by_role(user):
    if user.is_superuser or user.role == 'admin':
        return redirect('manager_dashboard')
    elif user.role == 'teacher':
        return redirect('teacher_dashboard')
    elif user.role == 'student':
        return redirect('student_dashboard')
    return redirect('login')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def profile_view(request):
    if request.method == 'POST':
        updated = False
        if request.FILES.get('personal_photo'):
            request.user.personal_photo = request.FILES['personal_photo']
            updated = True
        if request.FILES.get('birth_certificate_photo'):
            request.user.birth_certificate_photo = request.FILES['birth_certificate_photo']
            updated = True
        if updated:
            request.user.save()
            messages.success(request, 'تصاویر پروفایل و مدارک شما با موفقیت ثبت شد.')
        return redirect('profile')

    return render(request, 'profile.html')