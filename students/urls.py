from django.urls import path

from students.views import add_student, delete_student, edit_student, student_list


urlpatterns = [
    path('', student_list, name='student_list'),
    path('add/', add_student, name='add_student'),
    path('edit/<int:student_id>/', edit_student, name='edit_student'),
    path('delete/<int:student_id>/', delete_student, name='delete_student'),
]