"""
URL configuration for online_exam project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.main_page, name='main_page'),
    # path('', include('core.urls')),  # 👈 make sure this line exists
    # logins
    path('login/admin/', views.admin_login, name='admin_login'),
    path('login/teacher/', views.teacher_login, name='teacher_login'),
    path('login/student/', views.student_login, name='student_login'),

    # dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),


    # path('admin/add_teacher/', views.add_teacher, name='add_teacher'),
    # path('admin/add_student/', views.add_student, name='add_student'),

    # logout
    path('logout/', views.user_logout, name='logout'),


# Add teacher/student pages    path('add-teacher/', views.add_teacher, name='add_teacher'),
    # path('add-student/', views.add_student, name='add_student'),

    # path('admin/teachers-list/', views.teachers_list, name='teachers_list'),
    # path('admin/students-list/', views.students_list, name='students_list'),

# Add teacher/student (admin)
    path('add-teacher/', views.add_teacher, name='add_teacher'),
    path('add-student/', views.add_student, name='add_student'),

    # Lists
    path('teachers-list/', views.teachers_list, name='teachers_list'),
    path('students-list/', views.students_list, name='students_list'),

    path('student/profile/', views.student_profile, name='student_profile'),
    path('student/exam/', views.student_exam, name='student_exam'),

    # URL for editing a student
    path('edit-student/<int:pk>/', views.edit_student, name='edit_student'),
    path('teacher/question-papers/', views.teacher_question_papers, name='teacher_question_papers'),
    path('teacher/exam/<int:exam_id>/answers/', views.view_answers, name='view_answers'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
