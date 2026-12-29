import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
class School(models.Model):
    class SchoolType(models.TextChoices):
        PRIVATE='private','Private'
        PUBLIC='public','Public / Government'
    name=models.CharField(max_length=180)
    slug=models.SlugField(max_length=200,unique=True)
    school_type=models.CharField(max_length=20,choices=SchoolType.choices)
    country=models.CharField(max_length=80,default='Nigeria')
    state=models.CharField(max_length=100,blank=True)
    local_government_area=models.CharField(max_length=120,blank=True)
    address=models.TextField(blank=True)
    email=models.EmailField(blank=True)
    phone=models.CharField(max_length=40,blank=True)
    is_active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name
class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER='owner','School owner'; ADMIN='admin','School administrator'; PRINCIPAL='principal','Principal / Headteacher'; TEACHER='teacher','Teacher'; FINANCE='finance','Finance / Bursar'; LIBRARIAN='librarian','Librarian'; PARENT='parent','Parent / Guardian'; STUDENT='student','Student'
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='school_memberships')
    school=models.ForeignKey(School,on_delete=models.CASCADE,related_name='memberships')
    role=models.CharField(max_length=20,choices=Role.choices)
    is_active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['user','school'],name='unique_user_school_membership')]
class AcademicYear(models.Model):
    school=models.ForeignKey(School,on_delete=models.CASCADE,related_name='academic_years')
    name=models.CharField(max_length=40); starts_on=models.DateField(); ends_on=models.DateField(); is_current=models.BooleanField(default=False)
    class Meta: unique_together=[('school','name')]; ordering=['-starts_on']
class ClassRoom(models.Model):
    school=models.ForeignKey(School,on_delete=models.CASCADE,related_name='classrooms')
    name=models.CharField(max_length=80); level=models.CharField(max_length=30,blank=True)
    class_teacher=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL)
    capacity=models.PositiveIntegerField(default=40); is_active=models.BooleanField(default=True)
    class Meta: unique_together=[('school','name')]; ordering=['name']
class Student(models.Model):
    school=models.ForeignKey(School,on_delete=models.CASCADE,related_name='students')
    classroom=models.ForeignKey(ClassRoom,null=True,blank=True,on_delete=models.SET_NULL,related_name='students')
    admission_number=models.CharField(max_length=60); first_name=models.CharField(max_length=80); middle_name=models.CharField(max_length=80,blank=True); last_name=models.CharField(max_length=80)
    date_of_birth=models.DateField(null=True,blank=True); gender=models.CharField(max_length=20,blank=True); guardian_name=models.CharField(max_length=160,blank=True); guardian_phone=models.CharField(max_length=40,blank=True)
    is_active=models.BooleanField(default=True); enrolled_at=models.DateField(default=timezone.localdate); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['school','admission_number'],name='unique_school_admission_number')]; ordering=['last_name','first_name']
    def __str__(self): return f'{self.first_name} {self.last_name} ({self.admission_number})'
class AttendanceSession(models.Model):
    school=models.ForeignKey(School,on_delete=models.CASCADE,related_name='attendance_sessions'); classroom=models.ForeignKey(ClassRoom,on_delete=models.CASCADE,related_name='attendance_sessions'); date=models.DateField(default=timezone.localdate); recorded_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT); device_batch_id=models.UUIDField(default=uuid.uuid4,editable=False); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['school','classroom','date'],name='unique_class_attendance_day')]
class AttendanceRecord(models.Model):
    class Status(models.TextChoices): PRESENT='present','Present'; ABSENT='absent','Absent'; LATE='late','Late'; EXCUSED='excused','Excused'
    session=models.ForeignKey(AttendanceSession,on_delete=models.CASCADE,related_name='records'); student=models.ForeignKey(Student,on_delete=models.CASCADE,related_name='attendance_records'); status=models.CharField(max_length=12,choices=Status.choices); note=models.CharField(max_length=240,blank=True); updated_at=models.DateTimeField(auto_now=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['session','student'],name='unique_student_attendance_record')]
class AuditLog(models.Model):
    school=models.ForeignKey(School,null=True,blank=True,on_delete=models.SET_NULL); actor=models.ForeignKey(settings.AUTH_USER_MODEL,null=True,blank=True,on_delete=models.SET_NULL); action=models.CharField(max_length=100); object_type=models.CharField(max_length=100,blank=True); object_id=models.CharField(max_length=80,blank=True); summary=models.CharField(max_length=240,blank=True); ip_address=models.GenericIPAddressField(null=True,blank=True); created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
