from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    headline = models.CharField(max_length=160, blank=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=120, blank=True)
    target_role = models.CharField(max_length=120, blank=True)
    linkedin_url = models.URLField(max_length=250, blank=True)
    github_url = models.URLField(max_length=250, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    title = models.CharField(max_length=120, default='My resume')
    file = models.FileField(upload_to='resumes/')
    extracted_text = models.TextField(blank=True)
    skills = models.JSONField(default=list, blank=True)
    ats_score = models.PositiveIntegerField(default=0)
    predicted_career = models.CharField(max_length=120, blank=True)
    career_match = models.PositiveIntegerField(default=0)
    skill_gaps = models.JSONField(default=list, blank=True)
    learning_recommendations = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.user.username}'


class JobApplication(models.Model):
    STATUS_CHOICES = [
        ('saved', 'Saved'), ('applied', 'Applied'), ('interview', 'Interview'),
        ('offer', 'Offer'), ('rejected', 'Rejected'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    company = models.CharField(max_length=120)
    role = models.CharField(max_length=160)
    location = models.CharField(max_length=120, blank=True)
    job_url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='saved')
    applied_on = models.DateField(blank=True, null=True)
    interview_date = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.role} at {self.company}'


class AptitudeAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='aptitude_attempts')
    score = models.PositiveIntegerField(default=0)
    category_scores = models.JSONField(default=dict, blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']

    def __str__(self):
        return f'{self.user.username} aptitude score: {self.score}'
