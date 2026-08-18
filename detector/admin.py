from django.contrib import admin
from .models import EmailAnalysis


@admin.register(EmailAnalysis)
class EmailAnalysisAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'subject_preview', 'risk_level', 'risk_score',
        'spam_probability', 'phishing_probability', 'sentiment', 'created_at',
    )
    list_filter = ('risk_level', 'sentiment', 'created_at')
    search_fields = ('user__username', 'sender_email', 'subject', 'email_body')
    readonly_fields = (
        'user', 'sender_email', 'subject', 'email_body',
        'spam_probability', 'phishing_probability', 'url_risk_score',
        'risk_score', 'risk_level', 'sentiment',
        'detected_urls', 'detected_threats', 'explanation', 'recommendation',
        'source_filename', 'created_at',
    )
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)

    def subject_preview(self, obj):
        return obj.subject[:50] or '(no subject)'
    subject_preview.short_description = 'Subject'

    def has_add_permission(self, request):
        return False