from django.contrib import admin

from .models import AptitudeAttempt, JobApplication, Profile, Resume


@admin.register(AptitudeAttempt)
class AptitudeAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'score', 'completed_at')
    list_filter = ('score',)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'target_role', 'location')
    search_fields = ('user__username', 'target_role')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'ats_score', 'predicted_career', 'career_match', 'created_at')
    list_filter = ('predicted_career',)
    search_fields = ('user__username', 'title')


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('company', 'role', 'user', 'status', 'interview_date')
    list_filter = ('status',)
    search_fields = ('company', 'role', 'user__username')
