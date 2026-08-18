from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class EmailAnalysis(models.Model):
    """
    Stores the full result of running one email through the detection pipeline:
    spam/phishing scores, the combined risk score, sentiment, extracted URLs,
    detected threats, and a human-readable explanation.
    """

    class RiskLevel(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    class Sentiment(models.TextChoices):
        POSITIVE = 'POSITIVE', 'Positive'
        NEUTRAL = 'NEUTRAL', 'Neutral'
        NEGATIVE = 'NEGATIVE', 'Negative'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='email_analyses',
        help_text='The user who submitted this email for analysis.',
    )

    sender_email = models.EmailField(
        blank=True,
        help_text='Sender address as provided by the user. Optional — not every pasted email has a clean header.',
    )
    subject = models.CharField(max_length=998, blank=True)
    email_body = models.TextField(help_text='Full plain-text body of the email that was analyzed.')

    spam_probability = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text='Spam probability as a percentage, from the trained ML model.',
    )
    phishing_probability = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text='Phishing probability as a percentage, from the rule-based phishing detector.',
    )
    url_risk_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text='Aggregate suspicion score across all URLs found in the email.',
    )

    risk_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)],
        help_text='Final weighted risk score (see settings.RISK_WEIGHTS).',
    )
    risk_level = models.CharField(
        max_length=10,
        choices=RiskLevel.choices,
        help_text='Bucketed risk_score (see settings.RISK_THRESHOLDS).',
    )

    sentiment = models.CharField(max_length=10, choices=Sentiment.choices, default=Sentiment.NEUTRAL)

    detected_urls = models.JSONField(
        default=list, blank=True,
        help_text='List of dicts: [{"url": ..., "status": "suspicious", "reasons": [...]}, ...]',
    )
    detected_threats = models.JSONField(
        default=list, blank=True,
        help_text='List of short threat labels, e.g. ["Suspicious URL", "Urgent language"].',
    )
    explanation = models.JSONField(
        default=list, blank=True,
        help_text='List of human-readable explanation bullet points.',
    )
    recommendation = models.TextField(
        blank=True,
        help_text='Plain-language recommended action for the user.',
    )

    source_filename = models.CharField(
        max_length=255, blank=True, null=True,
        help_text='Original filename if this analysis came from an uploaded .txt/.eml file.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Email Analysis'
        verbose_name_plural = 'Email Analyses'
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['risk_level']),
        ]

    def __str__(self):
        subject_preview = self.subject[:40] or '(no subject)'
        return f'{subject_preview} — {self.risk_level} ({self.user.username})'

    @property
    def is_spam(self):
        return self.spam_probability >= 50.0

    @property
    def is_phishing(self):
        return self.phishing_probability >= 50.0