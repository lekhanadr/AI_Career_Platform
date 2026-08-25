from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import JobApplication, Profile, Resume


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('headline', 'bio', 'location', 'target_role', 'linkedin_url', 'github_url', 'avatar')
        widgets = {'bio': forms.Textarea(attrs={'rows': 4})}


class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ('title', 'file')
        widgets = {'file': forms.ClearableFileInput(attrs={'accept': '.pdf,.txt,.doc,.docx'})}


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ('company', 'role', 'location', 'job_url', 'status', 'applied_on', 'interview_date', 'notes')
        widgets = {
            'applied_on': forms.DateInput(attrs={'type': 'date'}),
            'interview_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }
