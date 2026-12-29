from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render
from .models import Membership,Student,ClassRoom,AttendanceSession
@login_required
def dashboard(request):
    memberships=Membership.objects.filter(user=request.user,is_active=True,school__is_active=True).select_related('school')
    selected=memberships.first(); context={'memberships':memberships,'active_membership':selected}
    if selected:
        school=selected.school
        context.update({'student_count':Student.objects.filter(school=school,is_active=True).count(),'class_count':ClassRoom.objects.filter(school=school,is_active=True).count(),'attendance_count':AttendanceSession.objects.filter(school=school).count(),'recent_students':Student.objects.filter(school=school,is_active=True).select_related('classroom')[:6]})
    return render(request,'school/dashboard.html',context)
def health(request): return JsonResponse({'status':'ok','service':'RIZQEN PRIME EDU'})
