from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, EmailAnalysisForm
from .ml.email_analyzer import analyze_email
from .models import EmailAnalysis
from django.db import models
from django.db.models import Count,Avg
from django.core.paginator import Paginator



def home_view(request):
    """Public landing page explaining the product."""
    return render(request, 'detector/home.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = RegisterForm()

    return render(request, 'detector/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def dashboard_view(request):

    # All analyses belonging to logged-in user
    analyses = EmailAnalysis.objects.filter(
        user=request.user
    )

    # Total emails analyzed
    total_analyzed = analyses.count()

    # Spam emails
    spam_detected = analyses.filter(
        spam_probability__gte=50
    ).count()

    # Phishing emails
    phishing_detected = analyses.filter(
        phishing_probability__gte=50
    ).count()

    # Critical threats
    critical_threats = analyses.filter(
        risk_level=EmailAnalysis.RiskLevel.CRITICAL
    ).count()

    # Recent analysis history
    recent_analyses = analyses[:10]

    context = {
        "total_analyzed": total_analyzed,
        "spam_detected": spam_detected,
        "phishing_detected": phishing_detected,
        "critical_threats": critical_threats,
        "recent_analyses": recent_analyses,
    }

    return render(
        request,
        "detector/dashboard.html",
        context
    )
@login_required
def analyze_email_view(request):

    result = None

    if request.method == "POST":

        form = EmailAnalysisForm(request.POST)

        if form.is_valid():

            sender_email = form.cleaned_data["sender_email"]
            subject = form.cleaned_data["subject"]
            body = form.cleaned_data["body"]

            try:
                result = analyze_email(sender_email=sender_email,subject=subject,body=body)
                spam = result["spam_detection"]
                phishing = result["phishing_detection"]
                url_data = result["url_analysis"]
                sentiment_data = result["sentiment_analysis"]
                pressure = result["emotional_pressure"]
                overall = result["overall_risk"]
                detected_threats = []

                if spam["label"] == "SPAM":
                    detected_threats.append("Spam email")

                if phishing["is_phishing"]:
                    detected_threats.append("Phishing detected")

                if url_data["url_score"] >= 30:
                    detected_threats.append("Suspicious URL")

                if pressure["pressure_score"] >= 40:
                    detected_threats.append(
                        "Emotional pressure"
                    )
                explanation = []

                explanation.extend(
                    phishing.get("reasons", [])
                )

                explanation.extend(
                    pressure.get("reasons", [])
                )

                explanation.extend(
                    overall.get("reasons", [])
                )
                detected_urls = []

                for url in url_data.get("urls", []):

                    detected_urls.append({
                        "url": url.get("url", ""),

                        "status": (
                            "suspicious"
                            if url.get(
                                "is_suspicious",
                                False
                            )
                            else "safe"
                        ),

                        "risk_score": url.get(
                            "risk_score",
                            0
                        ),

                        "risk_level": url.get(
                            "risk_level",
                            "LOW"
                        ),

                        "reasons": url.get(
                            "reasons",
                            []
                        ),
                    })
                risk_level = overall["risk_level"]

                if risk_level == "CRITICAL":

                    recommendation = (
                        "Do not open links, download "
                        "attachments, or provide personal "
                        "information. Delete the email or "
                        "report it."
                    )

                elif risk_level == "HIGH":

                    recommendation = (
                        "Do not click links or provide "
                        "credentials. Verify the sender "
                        "through an official channel."
                    )

                elif risk_level == "MEDIUM":

                    recommendation = (
                        "Exercise caution and verify "
                        "the sender before taking action."
                    )

                else:

                    recommendation = (
                        "No major security indicators "
                        "were detected. Continue using "
                        "normal email security practices."
                    )
                EmailAnalysis.objects.create(
                    user=request.user,
                    sender_email=sender_email,
                    subject=subject,
                    email_body=body,
                    spam_probability=spam["spam_probability"],
                    phishing_probability=phishing["phishing_score"],
                    url_risk_score=url_data["url_score"],
                    risk_score=overall["overall_score"],
                    risk_level=overall["risk_level"],
                    sentiment=sentiment_data["sentiment"]["sentiment"],
                    detected_urls=detected_urls,
                    detected_threats=detected_threats,
                    explanation=explanation,
                    recommendation=recommendation,
                )
            except Exception as e:
                form.add_error(
                    None,
                    f"Analysis error: {str(e)}"
                )

    else:
        form = EmailAnalysisForm()
    return render(
        request,
        "detector/analyze_email.html",
        {
            "form": form,
            "result": result,
        }
    )
@login_required
def analysis_detail_view(request, analysis_id):
    analysis = get_object_or_404(
        EmailAnalysis,
        id=analysis_id,
        user=request.user
    )

    context = {
        'analysis': analysis,
    }
    return render(
        request,
        'detector/analysis_detail.html',
        context
    )
@login_required
def analysis_history_view(request):
    analyses = EmailAnalysis.objects.filter(user=request.user)

    search = request.GET.get('search', '').strip()
    risk = request.GET.get('risk', '').strip()

    if search:
        analyses = analyses.filter(
            models.Q(subject__icontains=search) |
            models.Q(sender_email__icontains=search)
        )

    if risk:
        analyses = analyses.filter(risk_level=risk)

    paginator = Paginator(analyses, 10)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'analyses': page_obj,
        'page_obj': page_obj,
        'search': search,
        'selected_risk': risk,
        'risk_levels': EmailAnalysis.RiskLevel.choices,
    }

    return render(
        request,
        'detector/history.html',
        context
    )

@login_required
def reports_view(request):
    analyses = EmailAnalysis.objects.filter(user=request.user)

    total = analyses.count()

    spam_count = analyses.filter(
        spam_probability__gte=50
    ).count()

    phishing_count = analyses.filter(
        phishing_probability__gte=50
    ).count()

    critical_count = analyses.filter(
        risk_level='CRITICAL'
    ).count()

    high_count = analyses.filter(
        risk_level='HIGH'
    ).count()

    medium_count = analyses.filter(
        risk_level='MEDIUM'
    ).count()

    low_count = analyses.filter(
        risk_level='LOW'
    ).count()

    average_risk = analyses.aggregate(
        average=Avg('risk_score')
    )['average'] or 0

    context = {
        'total': total,
        'spam_count': spam_count,
        'phishing_count': phishing_count,
        'critical_count': critical_count,
        'high_count': high_count,
        'medium_count': medium_count,
        'low_count': low_count,
        'average_risk': average_risk,
    }

    return render(
        request,
        'detector/reports.html',
        context
    )
@login_required
def profile_view(request):
    user = request.user

    total_analyses = EmailAnalysis.objects.filter(
        user=user
    ).count()

    context = {
        'user': user,
        'total_analyses': total_analyses,
    }

    return render(
        request,
        'detector/profile.html',
        context
    )