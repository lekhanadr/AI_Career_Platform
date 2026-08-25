from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import JobApplication, Profile, Resume
from .services import analyze_resume, job_recommendations


class CareerPlatformTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alex', password='StrongPass123!')
        Profile.objects.create(user=self.user)

    def test_registration_creates_profile_and_logs_user_in(self):
        response = self.client.post(reverse('register'), {
            'username': 'new-user',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'new@example.com',
            'password1': 'StrongPass123!x',
            'password2': 'StrongPass123!x',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='new-user').exists())
        self.assertTrue(Profile.objects.filter(user__username='new-user').exists())

    def test_login_reaches_dashboard(self):
        self.assertTrue(self.client.login(username='alex', password='StrongPass123!'))
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Good work starts with a clear next move.')

    def test_profile_accepts_social_links(self):
        self.client.login(username='alex', password='StrongPass123!')
        response = self.client.post(reverse('profile'), {
            'headline': 'Backend builder',
            'bio': 'Building useful tools.',
            'location': 'Remote',
            'target_role': 'Backend Developer',
            'linkedin_url': 'https://www.linkedin.com/in/alex',
            'github_url': 'https://github.com/alex',
        })
        self.assertRedirects(response, reverse('profile'))
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.github_url, 'https://github.com/alex')
        self.assertEqual(profile.linkedin_url, 'https://www.linkedin.com/in/alex')

    def test_resume_upload_analyzes_text(self):
        self.client.login(username='alex', password='StrongPass123!')
        resume = SimpleUploadedFile('resume.txt', b'Python SQL pandas Django experience education projects')
        response = self.client.post(reverse('resume-upload'), {'title': 'Alex resume', 'file': resume})
        created = Resume.objects.get(user=self.user)
        self.assertRedirects(response, reverse('resume-detail', kwargs={'resume_id': created.id}))
        self.assertIn('Python', created.skills)
        self.assertTrue(created.ats_score > 0)
        self.assertTrue(created.predicted_career)

    def test_application_is_private_to_owner(self):
        other = User.objects.create_user(username='other', password='StrongPass123!')
        application = JobApplication.objects.create(user=other, company='Acme', role='Developer')
        self.client.login(username='alex', password='StrongPass123!')
        response = self.client.get(reverse('application-edit', kwargs={'application_id': application.id}))
        self.assertEqual(response.status_code, 404)

    def test_analysis_and_recommendations_are_consistent(self):
        result = analyze_resume('Python SQL machine learning data analysis experience education projects')
        self.assertEqual(result['predicted_career'], 'Data Scientist')
        self.assertEqual(result['career_match'], 100)
        resume = Resume(predicted_career=result['predicted_career'], career_match=result['career_match'])
        self.assertEqual(len(job_recommendations(resume)), 3)
