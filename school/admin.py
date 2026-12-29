from django.contrib import admin
from .models import School,Membership,AcademicYear,ClassRoom,Student,AttendanceSession,AttendanceRecord,AuditLog
@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display=('name','school_type','state','local_government_area','is_active'); search_fields=('name','state','local_government_area'); list_filter=('school_type','state','is_active')
admin.site.register([Membership,AcademicYear,ClassRoom,Student,AttendanceSession,AttendanceRecord,AuditLog])
