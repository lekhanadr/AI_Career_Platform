from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobApplicationForm, ProfileForm, RegistrationForm, ResumeForm
from .models import AptitudeAttempt, JobApplication, Profile, Resume
from .services import APTITUDE_QUESTIONS, analyze_resume, career_matches, extract_text, job_recommendations, score_aptitude


class SignInView(LoginView):
    template_name = 'core/login.html'
    redirect_authenticated_user = True


class SignOutView(LogoutView):
    next_page = 'login'


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        Profile.objects.create(user=user)
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html', {'form': form})


@login_required
def dashboard(request):
    resume = request.user.resumes.first()
    applications = request.user.applications.all()
    status_counts = {key: applications.filter(status=key).count() for key, _ in JobApplication.STATUS_CHOICES}
    upcoming_interviews = applications.filter(interview_date__gte=timezone.now()).order_by('interview_date')[:3]
    matches = career_matches(resume.skills) if resume else []
    context = {'resume': resume, 'status_counts': status_counts, 'applications': applications[:5], 'recommendations': job_recommendations(resume) if resume else [], 'aptitude': request.user.aptitude_attempts.first(), 'career_matches': matches, 'upcoming_interviews': upcoming_interviews}
    return render(request, 'core/dashboard.html', context)


@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'core/profile.html', {'form': form})


@login_required
def resume_upload(request):
    form = ResumeForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        resume = form.save(commit=False)
        resume.user = request.user
        resume.extracted_text = extract_text(resume.file)
        target_role = getattr(request.user, 'profile', None)
        analysis = analyze_resume(resume.extracted_text, target_role.target_role if target_role else '')
        for key, value in analysis.items():
            setattr(resume, key, value)
        resume.save()
        messages.success(request, 'Resume analyzed successfully.')
        return redirect('resume-detail', resume_id=resume.id)
    return render(request, 'core/resume_upload.html', {'form': form})


@login_required
def resume_detail(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    return render(request, 'core/resume_detail.html', {'resume': resume, 'recommendations': job_recommendations(resume), 'career_matches': career_matches(resume.skills)})


@login_required
def aptitude(request):
    if request.method == 'POST':
        score, category_scores = score_aptitude(request.POST)
        attempt = AptitudeAttempt.objects.create(user=request.user, score=score, category_scores=category_scores)
        return render(request, 'core/aptitude_result.html', {'attempt': attempt})
    return render(request, 'core/aptitude.html', {'questions': APTITUDE_QUESTIONS})


@login_required
def jobs(request):
    resume = request.user.resumes.first()
    query = request.GET.get('q', '').strip()
    recommendations = job_recommendations(resume) if resume else []
    if query:
        recommendations = [job for job in recommendations if query.lower() in f"{job['role']} {job['company']} {job['location']}".lower()]
    if request.method == 'POST':
        JobApplication.objects.create(
            user=request.user,
            company=request.POST.get('company', ''),
            role=request.POST.get('role', ''),
            location=request.POST.get('location', ''),
            status='saved',
        )
        messages.success(request, 'Job saved to your application tracker.')
        return redirect('applications')
    return render(request, 'core/jobs.html', {'recommendations': recommendations, 'query': query, 'has_resume': bool(resume)})


@login_required
def applications(request):
    status = request.GET.get('status', '').strip()
    items = request.user.applications.all()
    if status in dict(JobApplication.STATUS_CHOICES):
        items = items.filter(status=status)
    form = JobApplicationForm(request.POST or None)
    if form.is_valid():
        item = form.save(commit=False)
        item.user = request.user
        item.save()
        messages.success(request, 'Application added.')
        return redirect('applications')
    return render(request, 'core/applications.html', {'applications': items, 'form': form, 'selected_status': status, 'status_choices': JobApplication.STATUS_CHOICES})


@login_required
def application_update(request, application_id):
    item = get_object_or_404(JobApplication, id=application_id, user=request.user)
    form = JobApplicationForm(request.POST or None, instance=item)
    if form.is_valid():
        form.save()
        return redirect('applications')
    return render(request, 'core/application_edit.html', {'form': form, 'application': item})


@login_required
def application_delete(request, application_id):
    item = get_object_or_404(JobApplication, id=application_id, user=request.user)
    if request.method == 'POST':
        item.delete()
    return redirect('applications')
