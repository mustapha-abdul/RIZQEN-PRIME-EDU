from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from school import views
urlpatterns=[
 path('admin/',admin.site.urls),
 path('login/',auth_views.LoginView.as_view(template_name='registration/login.html'),name='login'),
 path('logout/',auth_views.LogoutView.as_view(),name='logout'),
 path('setup-school/',views.school_setup,name='school_setup'),
 path('students/',views.students,name='students'),
 path('classes/',views.classrooms,name='classrooms'),
 path('attendance/',views.attendance,name='attendance'),
 path('',views.dashboard,name='dashboard'),
 path('health/',views.health,name='health'),
]
