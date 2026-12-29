from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.text import slugify
from .models import Membership, Student, ClassRoom, AttendanceSession, School, AuditLog

@login_required
def dashboard(request):
    memberships = Membership.objects.filter(user=request.user, is_active=True, school__is_active=True).select_related('school')
    selected = memberships.first()
    if not selected and request.user.is_superuser:
        return redirect('school_setup')
    context = {'memberships': memberships, 'active_membership': selected}
    if selected:
        school = selected.school
        context.update({
            'student_count': Student.objects.filter(school=school, is_active=True).count(),
            'class_count': ClassRoom.objects.filter(school=school, is_active=True).count(),
            'attendance_count': AttendanceSession.objects.filter(school=school).count(),
            'recent_students': Student.objects.filter(school=school, is_active=True).select_related('classroom')[:6],
        })
    return render(request, 'school/dashboard.html', context)

@login_required
def school_setup(request):
    if not request.user.is_superuser:
        return redirect('dashboard')
    if Membership.objects.filter(user=request.user, is_active=True).exists():
        return redirect('dashboard')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        school_type = request.POST.get('school_type', 'private')
        state = request.POST.get('state', '').strip()
        if not name:
            messages.error(request, 'Enter your school name to continue.')
        elif school_type not in School.SchoolType.values:
            messages.error(request, 'Choose a valid school type.')
        else:
            base_slug = slugify(name)[:180] or 'school'
            slug = base_slug
            suffix = 2
            while School.objects.filter(slug=slug).exists():
                slug = f'{base_slug[:190]}-{suffix}'
                suffix += 1
            with transaction.atomic():
                school = School.objects.create(name=name, slug=slug, school_type=school_type, state=state)
                Membership.objects.create(user=request.user, school=school, role=Membership.Role.OWNER)
                AuditLog.objects.create(school=school, actor=request.user, action='school.created', object_type='School', object_id=str(school.pk), summary='Initial school workspace created.')
            messages.success(request, 'Your school workspace is ready.')
            return redirect('dashboard')
    return render(request, 'school/setup.html')

def health(request):
    return JsonResponse({'status': 'ok', 'service': 'RIZQEN PRIME EDU'})
