from django.shortcuts import render,redirect, get_object_or_404

# Create your views here.
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import TeacherForm, StudentForm, ExamPaperForm, AnswerSheetForm
from django.contrib.auth import get_user_model
User = get_user_model()
from .models import Student, ExamPaper, AnswerSheet , Teacher

# ------------------ Main Page ------------------
def main_page(request):
    return render(request, 'core/main_page.html')

# ------------------ Admin Login ------------------
def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user and user.role == 'admin':
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid admin credentials.')
    return render(request, 'core/admin_login.html')

# ------------------ Teacher Login ------------------
def teacher_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user and not user.is_superuser:
            login(request, user)
            return redirect('teacher_dashboard')
        else:
            messages.error(request, 'Invalid teacher credentials.')
    return render(request, 'core/teacher_login.html')

# ------------------ Student Login ------------------
def student_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user and not user.is_superuser:
            login(request, user)
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid student credentials.')
    return render(request, 'core/student_login.html')

# ------------------ Dashboards ------------------
@login_required(login_url='admin_login')
# def admin_dashboard(request):
#     if request.user.role != 'admin':
#         return redirect('main_page')
#     return render(request, 'core/admin_dashboard.html')
def admin_dashboard(request):
    if request.user.role != 'admin':
        messages.error(request, "You must be an admin to access this page.")
        return redirect('admin_login')
    
    # Optional: statistics
    teachers_count = Teacher.objects.count()
    students_count = Student.objects.count()

    return render(request, 'core/admin_dashboard.html', {
        'teachers_count': teachers_count,
        'students_count': students_count
    })


@login_required(login_url='teacher_login')
def teacher_dashboard(request):
    if request.user.role not in ['teacher', 'admin']:
        return redirect('main_page')
    # return render(request, 'core/teacher_dashboard.html')
    try:
        teacher = Teacher.objects.get(user=request.user)
        my_students_count = Student.objects.filter(teacher=teacher).count()
        my_students = Student.objects.filter(teacher=teacher).order_by('-created_at')
    except Teacher.DoesNotExist:
        my_students_count = 0
        my_students = []

    return render(request, 'core/teacher_dashboard.html', {
        'my_students_count': my_students_count,
        'my_students': my_students
    })

@login_required(login_url='teacher_login')
def view_answers(request, exam_id):
    # Show all answers for this exam (only if teacher owns it)
    exam = get_object_or_404(ExamPaper, id=exam_id, teacher=request.user)
    answers = exam.answers.all()
    return render(request, 'core/view_answers.html', {'exam': exam, 'answers': answers})

@login_required(login_url='student_login')
def student_dashboard(request):
    if request.user.role not in ['student', 'admin']:
        return redirect('main_page')
    
    try:
        student = Student.objects.get(user=request.user)
        return redirect('student_profile')  # redirect to detailed profile
    except Student.DoesNotExist:
        messages.warning(request, "Your student profile has not been added yet. Contact your teacher.")
        student = None
    
    return render(request, 'core/student_dashboard.html', {'student': student})
def user_logout(request):
    logout(request)
    return redirect('main_page')

@login_required
def student_profile(request):
    try:
        student = Student.objects.get(user=request.user)
    except Student.DoesNotExist:
        messages.error(request, "Your student profile has not been added yet. Please contact your teacher.")
        return redirect('student_dashboard')
    
    return render(request, 'core/student_profile.html', {'student': student})
@login_required
def student_exam(request):
    exams = ExamPaper.objects.all()
    student = get_object_or_404(Student, user=request.user)

    if request.method == 'POST':
        exam_id = request.POST.get('exam_id')
        exam = get_object_or_404(ExamPaper, id=exam_id)
        answer_image = request.FILES.get('answer_image')

        if answer_image:
            AnswerSheet.objects.create(student=student, exam=exam, answer_image=answer_image)
            messages.success(request, 'Answer sheet uploaded successfully!')
        else:
            messages.error(request, 'Please select a file to upload.')

    uploaded_answers = AnswerSheet.objects.filter(student=student)
    return render(request, 'core/student_exam.html', {'exams': exams,  'uploaded_answers': uploaded_answers})



# core/views.py
@login_required
def teacher_exam_submissions(request):
    exams = ExamPaper.objects.filter(teacher=request.user)
    submissions = AnswerSheet.objects.filter(exam__in=exams)
    return render(request, 'core/teacher_exam_submissions.html', {'submissions': submissions})
                                                  
# ---------------------------
# View to add a Teacher (Admin Only)
# ---------------------------
# def add_teacher(request):
    # Check if the logged-in user is admin (superuser)
    # if not request.user.is_superuser:
    #     messages.error(request, "Only admins can add teachers.")
    #     return redirect('admin_dashboard')  # Redirect non-admins
def add_teacher(request):
    # Check if the logged-in user is admin (either superuser or role='admin')
    if not request.user.is_superuser and request.user.role != 'admin':
        messages.error(request, "Only admins can add teachers.")
        return redirect('admin_dashboard')
    

    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            # Create a User object for the teacher
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.create_user(username=username, password=password,role='teacher')

            # Save the teacher profile linked to the User
            teacher = form.save(commit=False)
            teacher.user = user
            teacher.save()

            messages.success(request, f"Teacher '{teacher.full_name}' added successfully!")
            return redirect('admin_dashboard')  # Redirect to admin dashboard
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = TeacherForm()

    # Render the add_teacher template
    return render(request, 'core/add_teacher.html', {'form': form})

# ---------------------------
# View to add a Student (Teacher Only)
# ---------------------------
# def add_student(request):
    # Only teachers (staff users) can add students
    # if not request.user.is_staff:
    #     messages.error(request, "Only teachers can add students.")
    #     return redirect('teacher_dashboard')  # Redirect non-teachers
def add_student(request):
    # Only teachers or admins can add students
    if request.user.role not in ['teacher', 'admin']:
        messages.error(request, "Only teachers can add students.")
        return redirect('teacher_dashboard')
    
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            # Create a User object for the student
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = User.objects.create_user(username=username, password=password)

            # Save the student profile linked to the User
            student = form.save(commit=False)
            try:
                teacher = Teacher.objects.get(user=request.user)  # Assign logged-in teacher
            except Teacher.DoesNotExist:
                messages.error(request, "Teacher profile not found.")
                return redirect('teacher_dashboard')

            student.user = user
            student.teacher = teacher
            student.save()

            messages.success(request, f"Student '{student.full_name}' added successfully!")
            return redirect('teacher_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudentForm()  # Empty form for GET request

    # Render the add_student template
    return render(request, 'core/add_student.html', {'form': form})


# ---------------------------
# teachers_list
# ---------------------------
def teachers_list(request):
    if not request.user.is_authenticated or request.user.role != 'admin':
        messages.error(request, "Only admins can view teachers.")
        return redirect('admin_login')

    teachers = Teacher.objects.all()
    return render(request, 'core/teachers_list.html', {'teachers': teachers})
# ---------------------------
# students_list
# ---------------------------
# @login_required(login_url='admin_login')
# def students_list(request):
#     if not request.user.is_authenticated or request.user.role != 'admin':
#         messages.error(request, "Only admins can view students.")
#         return redirect('admin_login')

#     classes = {}
#     for student in Student.objects.select_related('teacher').all():
#         key = f"{student.class_name} - {student.section or 'No Section'}"
#         classes.setdefault(key, []).append(student)

#     return render(request, 'core/students_list.html', {'classes': classes})
@login_required(login_url='admin_login')  # keep login required
def students_list(request):
    # Allow both admins and teachers
    if not request.user.is_authenticated or request.user.role not in ['admin', 'teacher']:
        messages.error(request, "Only admins and teachers can view students.")
        return redirect('main_page')  # redirect to main page if unauthorized

    # Fetch students
    if request.user.role == 'teacher':
        # Teachers see only their own students
        from .models import Teacher
        try:
            teacher = Teacher.objects.get(user=request.user)
            students = Student.objects.filter(teacher=teacher)
        except Teacher.DoesNotExist:
             students = Student.objects.none()
    else:
        # Admins see all students
        students = Student.objects.all()

    # Group students by class and section (optional)
    classes = {}
    for student in students.select_related('teacher'):
        key = f"{student.class_name} - {student.section or 'No Section'}"
        classes.setdefault(key, []).append(student)

    return render(request, 'core/students_list.html', {'classes': classes})




@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)

    # Optional: only allow teacher/admin to edit
    if request.user.role not in ['teacher', 'admin']:
        return redirect('main_page')

    if request.method == 'POST':
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f"{student.full_name} updated successfully!")
            return redirect('students_list')  # redirect to the students list
        print(form.errors)
    else:
        
        form = StudentForm(instance=student)

    return render(request, 'core/edit_student.html', {'form': form, 'student': student})



@login_required
def teacher_question_papers(request):
    # Teachers
    if request.user.role == 'teacher':
        papers = ExamPaper.objects.filter(teacher=request.user)

        # Handle new paper upload
        if request.method == 'POST':
            form = ExamPaperForm(request.POST, request.FILES)
            if form.is_valid():
                new_paper = form.save(commit=False)
                new_paper.teacher = request.user
                new_paper.save()
                messages.success(request, 'Question paper uploaded successfully!')
                return redirect('teacher_question_papers')
        else:
            form = ExamPaperForm()

    # Admins
    elif request.user.role == 'admin':
        papers = ExamPaper.objects.all()
        form = None  # Admin cannot upload

    # Others (students)
    else:
        return redirect('main_page')

    return render(request, 'core/teacher_question_papers.html', {'papers': papers, 'form': form})





@login_required
def student_exam_list(request):
    # Filter exams based on student's class
    student_class = request.user.student.class_name  # adjust if you have a Student model
    exams = ExamPaper.objects.filter(class_name=student_class)
    return render(request, 'core/student_exam_list.html', {'exams': exams})

@login_required(login_url='student_login')
def student_exam(request):
    papers = ExamPaper.objects.all()  # Or filtered by class/section
    return render(request, 'core/student_exam.html', {'papers': papers})



@login_required
def submit_answer(request, exam_id):
    exam = get_object_or_404(ExamPaper, id=exam_id)

    # 1) ROLE VALIDATION — only student can upload
    if getattr(request.user, 'role', '') != 'student':
        messages.error(request, "Only students can upload answer sheets.")
        return redirect('student_dashboard')

    # 3) DUPLICATE PREVENTION
    already_uploaded = AnswerSheet.objects.filter(
        exam=exam,
        student=request.user
    ).first()

    if already_uploaded:
        messages.warning(request, "You have already uploaded your answer sheet for this exam.")
        return redirect('student_exam')  # student exam list page

    if request.method == "POST":
        # 2) CHECK IF FILE EXISTS
        file = request.FILES.get('answer_file')

        if not file:
            messages.error(request, "Please select a file before uploading.")
            return redirect('submit_answer', exam_id=exam_id)

        # OPTIONAL: file type validation
        allowed = ['application/pdf', 'image/jpeg', 'image/png']
        if file.content_type not in allowed:
            messages.error(request, "Only PDF, JPG, or PNG files are allowed.")
            return redirect('submit_answer', exam_id=exam_id)

        # SAVE
        AnswerSheet.objects.create(
            exam=exam,
            student=request.user,
            answer_file=file
        )

        messages.success(request, "Answer sheet uploaded successfully!")
        return redirect('student_exam')

    return render(request, 'core/student_upload_answer.html', {'exam': exam})








@login_required
def evaluate_answer(request, answer_id):
    if request.user.role != 'teacher':
        messages.error(request, "Only teachers can evaluate.")
        return redirect('teacher_dashboard')

    answer = get_object_or_404(AnswerSheet, id=answer_id)

    if request.method == 'POST':
        file = request.FILES.get('teacher_file')
        score = request.POST.get('score')

        if score == "":
            messages.error(request, "Please enter a score.")
            return redirect('evaluate_answer', answer_id=answer_id)

        # Upload corrected paper (optional)
        if file:
            answer.teacher_file = file

        answer.score = score
        answer.save()

        messages.success(request, "Evaluation saved successfully!")
        return redirect('teacher_exam_list')

    return render(request, 'core/teacher_evaluate.html', {'answer': answer})
