from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.text import slugify
from .models import Membership, Student, ClassRoom, AttendanceSession, AttendanceRecord, School, AuditLog

def active_membership(request):
    return Membership.objects.filter(user=request.user,is_active=True,school__is_active=True).select_related('school').first()

def can_manage(membership):
    return membership and membership.role in ('owner','admin','principal')

@login_required
def dashboard(request):
    memberships=Membership.objects.filter(user=request.user,is_active=True,school__is_active=True).select_related('school')
    selected=memberships.first()
    if not selected and request.user.is_superuser: return redirect('school_setup')
    context={'memberships':memberships,'active_membership':selected}
    if selected:
        school=selected.school
        context.update({'student_count':Student.objects.filter(school=school,is_active=True).count(),'class_count':ClassRoom.objects.filter(school=school,is_active=True).count(),'attendance_count':AttendanceSession.objects.filter(school=school).count(),'recent_students':Student.objects.filter(school=school,is_active=True).select_related('classroom')[:6]})
    return render(request,'school/dashboard.html',context)

@login_required
def school_setup(request):
    if not request.user.is_superuser: return redirect('dashboard')
    if Membership.objects.filter(user=request.user,is_active=True).exists(): return redirect('dashboard')
    if request.method=='POST':
        name=request.POST.get('name','').strip(); school_type=request.POST.get('school_type','private'); state=request.POST.get('state','').strip()
        if not name: messages.error(request,'Enter your school name.')
        elif school_type not in School.SchoolType.values: messages.error(request,'Choose a valid school type.')
        else:
            base=slugify(name)[:180] or 'school'; slug=base; n=2
            while School.objects.filter(slug=slug).exists(): slug=f'{base[:190]}-{n}'; n+=1
            with transaction.atomic():
                school=School.objects.create(name=name,slug=slug,school_type=school_type,state=state)
                Membership.objects.create(user=request.user,school=school,role=Membership.Role.OWNER)
                AuditLog.objects.create(school=school,actor=request.user,action='school.created',object_type='School',object_id=str(school.pk),summary='Initial school workspace created.')
            messages.success(request,'Your school workspace is ready.'); return redirect('dashboard')
    return render(request,'school/setup.html')

@login_required
def students(request):
    m=active_membership(request)
    if not m: return redirect('school_setup' if request.user.is_superuser else 'login')
    qs=Student.objects.filter(school=m.school).select_related('classroom')
    if request.method=='POST':
        if not can_manage(m): return HttpResponseForbidden('You do not have permission to add students.')
        admission=request.POST.get('admission_number','').strip()
        first=request.POST.get('first_name','').strip(); last=request.POST.get('last_name','').strip()
        classroom_id=request.POST.get('classroom') or None
        classroom=ClassRoom.objects.filter(pk=classroom_id,school=m.school).first() if classroom_id else None
        if not admission or not first or not last: messages.error(request,'Admission number, first name and last name are required.')
        elif Student.objects.filter(school=m.school,admission_number=admission).exists(): messages.error(request,'That admission number already exists.')
        else:
            s=Student.objects.create(school=m.school,admission_number=admission,first_name=first,last_name=last,middle_name=request.POST.get('middle_name','').strip(),gender=request.POST.get('gender',''),guardian_name=request.POST.get('guardian_name','').strip(),guardian_phone=request.POST.get('guardian_phone','').strip(),classroom=classroom)
            AuditLog.objects.create(school=m.school,actor=request.user,action='student.created',object_type='Student',object_id=str(s.pk),summary=f'Student {s.admission_number} enrolled.')
            messages.success(request,'Student enrolled successfully.'); return redirect('students')
    return render(request,'school/module.html',{'module':'Students','description':'Student admission, class placement and guardian records.','rows':qs,'classes':ClassRoom.objects.filter(school=m.school,is_active=True),'can_manage':can_manage(m),'kind':'students'})

@login_required
def classrooms(request):
    m=active_membership(request)
    if not m: return redirect('school_setup' if request.user.is_superuser else 'login')
    qs=ClassRoom.objects.filter(school=m.school).annotate(total_students=Count('students'))
    if request.method=='POST':
        if not can_manage(m): return HttpResponseForbidden('You do not have permission to manage classes.')
        name=request.POST.get('name','').strip()
        if not name: messages.error(request,'Enter a class name.')
        elif ClassRoom.objects.filter(school=m.school,name__iexact=name).exists(): messages.error(request,'This class already exists.')
        else:
            ClassRoom.objects.create(school=m.school,name=name,level=request.POST.get('level','').strip(),capacity=int(request.POST.get('capacity') or 40))
            messages.success(request,'Class created.'); return redirect('classrooms')
    return render(request,'school/module.html',{'module':'Classes & groups','description':'Organise learners into classes and year groups.','rows':qs,'can_manage':can_manage(m),'kind':'classes'})

@login_required
def attendance(request):
    m=active_membership(request)
    if not m: return redirect('school_setup' if request.user.is_superuser else 'login')
    classes=ClassRoom.objects.filter(school=m.school,is_active=True)
    selected=classes.filter(pk=request.GET.get('class') or request.POST.get('class')).first()
    day=request.POST.get('date') or request.GET.get('date') or str(date.today())
    if request.method=='POST':
        if not selected: messages.error(request,'Select a valid class.')
        else:
            with transaction.atomic():
                session,_=AttendanceSession.objects.get_or_create(school=m.school,classroom=selected,date=day,defaults={'recorded_by':request.user})
                valid=Student.objects.filter(school=m.school,classroom=selected,is_active=True)
                for student in valid:
                    status=request.POST.get(f'status_{student.pk}','absent')
                    if status not in AttendanceRecord.Status.values: status='absent'
                    AttendanceRecord.objects.update_or_create(session=session,student=student,defaults={'status':status})
                AuditLog.objects.create(school=m.school,actor=request.user,action='attendance.saved',object_type='AttendanceSession',object_id=str(session.pk),summary=f'Attendance saved for {selected.name} on {day}.')
            messages.success(request,'Attendance saved successfully.'); return redirect(f'/attendance/?class={selected.pk}&date={day}')
    learner_rows=[]
    if selected:
        session=AttendanceSession.objects.filter(school=m.school,classroom=selected,date=day).first()
        existing={r.student_id:r.status for r in session.records.all()} if session else {}
        learner_rows=[{'student':s,'status':existing.get(s.pk,'present')} for s in Student.objects.filter(school=m.school,classroom=selected,is_active=True)]
    return render(request,'school/module.html',{'module':'Attendance','description':'Daily class register. Choose a class and mark each learner.','classes':classes,'selected_class':selected,'day':day,'learner_rows':learner_rows,'can_manage':m.role in ('owner','admin','principal','teacher'),'kind':'attendance'})

@login_required
def health(request): return JsonResponse({'status':'ok','service':'RIZQEN PRIME EDU'})
