from django.test import TestCase
from django.urls import reverse

from students.models import Student


class StudentListFeatureTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = Student.objects.create(
            roll_number='S003',
            student_name='Alice Adams',
            age=20,
            gender=Student.Gender.FEMALE,
            department='Science',
            email='alice@example.com',
            phone='5550000003',
            marks=90,
        )
        cls.bob = Student.objects.create(
            roll_number='S001',
            student_name='Bob Brown',
            age=21,
            gender=Student.Gender.MALE,
            department='Arts',
            email='bob@example.com',
            phone='5550000001',
            marks=75,
        )
        cls.charlie = Student.objects.create(
            roll_number='S002',
            student_name='Charlie Clark',
            age=19,
            gender=Student.Gender.OTHER,
            department='Science',
            email='charlie@example.com',
            phone='5550000002',
            marks=85,
        )

    def test_dashboard_shows_directory_statistics(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 3)
        self.assertEqual(response.context['department_count'], 2)
        self.assertEqual(response.context['filtered_student_count'], 3)
        self.assertContains(response, 'Average marks')

    def test_department_and_gender_filters_can_be_combined(self):
        response = self.client.get(
            '/',
            {'department': 'Science', 'gender': Student.Gender.OTHER},
        )

        self.assertEqual(list(response.context['students']), [self.charlie])

    def test_sorting_uses_only_supported_fields(self):
        response = self.client.get('/', {'sort': 'marks_asc'})

        self.assertEqual(
            list(response.context['students']),
            [self.bob, self.charlie, self.alice],
        )

    def test_pagination_keeps_search_filters_and_sort_parameters(self):
        Student.objects.bulk_create([
            Student(
                roll_number=f'PAGE-{number:02}',
                student_name=f'Page Student {number:02}',
                age=20,
                gender=Student.Gender.OTHER,
                department='Science',
                email=f'page{number:02}@example.com',
                phone=f'555{number:07}',
                marks=60 + number,
            )
            for number in range(11)
        ])

        response = self.client.get(
            '/',
            {
                'q': 'PAGE',
                'department': 'Science',
                'gender': Student.Gender.OTHER,
                'sort': 'marks_desc',
                'page': '2',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].number, 2)
        self.assertEqual(len(response.context['students']), 1)
        self.assertContains(response, 'department=Science')
        self.assertContains(response, 'gender=Other')
        self.assertContains(response, 'sort=marks_desc')
        self.assertContains(response, 'q=PAGE')

    def test_search_works_with_filters(self):
        response = self.client.get(
            '/',
            {'q': 's00', 'department': 'Science'},
        )

        self.assertEqual(
            list(response.context['students']),
            [self.alice, self.charlie],
        )

    def test_project_list_template_includes_csrf_protected_delete_forms(self):
        response = self.client.get('/')

        self.assertTemplateUsed(response, 'student_list.html')
        self.assertContains(response, '<h1 class="display-6 fw-bold mb-1">Student Records</h1>', html=True)
        self.assertContains(response, 'name="q"')
        self.assertContains(response, 'method="post"')
        self.assertContains(response, reverse('delete_student', args=[self.alice.pk]))
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_search_with_no_matches_shows_empty_search_state(self):
        response = self.client.get('/', {'q': 'no matching student'})

        self.assertContains(response, 'No search results found')
        self.assertContains(response, 'Try changing your search or filters.')

    def test_edit_page_renders_existing_student_values(self):
        response = self.client.get(reverse('edit_student', args=[self.alice.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_student.html')
        self.assertContains(response, 'Edit Student')
        self.assertContains(response, 'value="Alice Adams"')
        self.assertContains(response, 'value="S003"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_delete_confirmation_get_does_not_delete_student(self):
        response = self.client.get(reverse('delete_student', args=[self.alice.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'students/student_confirm_delete.html')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertTrue(Student.objects.filter(pk=self.alice.pk).exists())

    def test_delete_post_deletes_student(self):
        response = self.client.post(reverse('delete_student', args=[self.alice.pk]))

        self.assertRedirects(response, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=self.alice.pk).exists())
