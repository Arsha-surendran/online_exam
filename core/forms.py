from django import forms
from django.contrib.auth.models import User
from .models import Teacher, Student,ExamPaper, AnswerSheet

class TeacherForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Teacher
        fields = ['full_name', 'subject']

# class StudentForm(forms.ModelForm):
#     username = forms.CharField(max_length=150)
#     password = forms.CharField(widget=forms.PasswordInput)
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = '__all__'

    class Meta:
        model = Student
        fields = [
            'user', 'teacher', 'full_name', 'roll_number', 'section',
            'class_name', 'dob', 'email', 'contact_number', 'profile_photo'
        ]



class ExamPaperForm(forms.ModelForm):
    class Meta:
        model = ExamPaper
        fields = ['exam_name', 'subject', 'class_name', 'section', 'date', 'file']


class AnswerSheetForm(forms.ModelForm):
    class Meta:
        model = AnswerSheet
        fields = ['exam','answer_file']