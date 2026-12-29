# Generated initial schema for RIZQEN PRIME EDU.
import uuid
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name="School", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=180)), ("slug", models.SlugField(max_length=200, unique=True)),
            ("school_type", models.CharField(choices=[("private","Private"),("public","Public / Government")], max_length=20)),
            ("country", models.CharField(default="Nigeria", max_length=80)), ("state", models.CharField(blank=True,max_length=100)),
            ("local_government_area",models.CharField(blank=True,max_length=120)),("address",models.TextField(blank=True)),
            ("email",models.EmailField(blank=True,max_length=254)),("phone",models.CharField(blank=True,max_length=40)),
            ("is_active",models.BooleanField(default=True)),("created_at",models.DateTimeField(auto_now_add=True)),
        ]),
        migrations.CreateModel(name="AuditLog", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("action",models.CharField(max_length=100)),("object_type",models.CharField(blank=True,max_length=100)),
            ("object_id",models.CharField(blank=True,max_length=80)),("summary",models.CharField(blank=True,max_length=240)),
            ("ip_address",models.GenericIPAddressField(blank=True,null=True)),("created_at",models.DateTimeField(auto_now_add=True)),
            ("actor",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
            ("school",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to="school.school")),
        ], options={"ordering":["-created_at"]}),
        migrations.CreateModel(name="AcademicYear", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("name",models.CharField(max_length=40)),("starts_on",models.DateField()),("ends_on",models.DateField()),("is_current",models.BooleanField(default=False)),
            ("school",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="academic_years",to="school.school")),
        ], options={"ordering":["-starts_on"],"unique_together":{("school","name")}}),
        migrations.CreateModel(name="ClassRoom", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("name",models.CharField(max_length=80)),("level",models.CharField(blank=True,max_length=30)),("capacity",models.PositiveIntegerField(default=40)),("is_active",models.BooleanField(default=True)),
            ("class_teacher",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
            ("school",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="classrooms",to="school.school")),
        ], options={"ordering":["name"],"unique_together":{("school","name")}}),
        migrations.CreateModel(name="Membership", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("role",models.CharField(choices=[("owner","School owner"),("admin","School administrator"),("principal","Principal / Headteacher"),("teacher","Teacher"),("finance","Finance / Bursar"),("librarian","Librarian"),("parent","Parent / Guardian"),("student","Student")],max_length=20)),
            ("is_active",models.BooleanField(default=True)),("created_at",models.DateTimeField(auto_now_add=True)),
            ("school",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="memberships",to="school.school")),
            ("user",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="school_memberships",to=settings.AUTH_USER_MODEL)),
        ], options={"constraints":[models.UniqueConstraint(fields=("user","school"),name="unique_user_school_membership")]}),
        migrations.CreateModel(name="Student", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("admission_number",models.CharField(max_length=60)),("first_name",models.CharField(max_length=80)),("middle_name",models.CharField(blank=True,max_length=80)),
            ("last_name",models.CharField(max_length=80)),("date_of_birth",models.DateField(blank=True,null=True)),("gender",models.CharField(blank=True,max_length=20)),
            ("guardian_name",models.CharField(blank=True,max_length=160)),("guardian_phone",models.CharField(blank=True,max_length=40)),
            ("is_active",models.BooleanField(default=True)),("enrolled_at",models.DateField(default=django.utils.timezone.localdate)),("created_at",models.DateTimeField(auto_now_add=True)),
            ("classroom",models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name="students",to="school.classroom")),
            ("school",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="students",to="school.school")),
        ], options={"ordering":["last_name","first_name"],"constraints":[models.UniqueConstraint(fields=("school","admission_number"),name="unique_school_admission_number")]}),
        migrations.CreateModel(name="AttendanceSession", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("date",models.DateField(default=django.utils.timezone.localdate)),("device_batch_id",models.UUIDField(default=uuid.uuid4,editable=False)),("created_at",models.DateTimeField(auto_now_add=True)),
            ("classroom",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="attendance_sessions",to="school.classroom")),
            ("recorded_by",models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to=settings.AUTH_USER_MODEL)),
            ("school",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="attendance_sessions",to="school.school")),
        ], options={"constraints":[models.UniqueConstraint(fields=("school","classroom","date"),name="unique_class_attendance_day")]}),
        migrations.CreateModel(name="AttendanceRecord", fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("status",models.CharField(choices=[("present","Present"),("absent","Absent"),("late","Late"),("excused","Excused")],max_length=12)),
            ("note",models.CharField(blank=True,max_length=240)),("updated_at",models.DateTimeField(auto_now=True)),
            ("session",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="records",to="school.attendancesession")),
            ("student",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="attendance_records",to="school.student")),
        ], options={"constraints":[models.UniqueConstraint(fields=("session","student"),name="unique_student_attendance_record")]}),
    ]
