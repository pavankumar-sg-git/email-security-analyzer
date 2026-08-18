"""
Unified Email Security Analyzer.

Combines:

1. Spam detection
2. Phishing detection
3. URL analysis
4. Risk scoring
5. Sentiment analysis
6. Emotional pressure analysis
"""

from .predict import predict_spam
from .phishing_detector import detect_phishing
from .url_analyzer import analyze_urls
from .risk_scoring import calculate_risk
from .sentiment_analyzer import analyze_email_sentiment


# ============================================================
# URL SCORE HELPER
# ============================================================

def calculate_url_score(url_results):
    """
    Calculate an overall URL risk score.

    If multiple URLs are present, the highest-risk URL
    is used because one dangerous URL can be enough
    to make an email dangerous.
    """

    if not url_results:
        return 0

    scores = [
        result.get("risk_score", 0)
        for result in url_results
    ]

    return max(scores)


# ============================================================
# UNIFIED EMAIL ANALYZER
# ============================================================

def analyze_email(
    sender_email="",
    subject="",
    body=""
):
    """
    Perform complete email security analysis.

    Returns:
        Dictionary containing all security results.
    """

    # --------------------------------------------------------
    # Validate input
    # --------------------------------------------------------

    if not any([
        sender_email.strip(),
        subject.strip(),
        body.strip()
    ]):

        raise ValueError(
            "Email must contain sender, subject or body."
        )


    # ========================================================
    # PHASE 4 — SPAM DETECTION
    # ========================================================

    spam_result = predict_spam(
        sender_email=sender_email,
        subject=subject,
        body=body
    )


    # ========================================================
    # PHASE 5 — PHISHING DETECTION
    # ========================================================

    phishing_result = detect_phishing(
        sender_email=sender_email,
        subject=subject,
        body=body
    )


    # ========================================================
    # PHASE 6 — URL ANALYSIS
    # ========================================================

    combined_text = (
        f"{sender_email} "
        f"{subject} "
        f"{body}"
    )

    url_results = analyze_urls(
        combined_text
    )


    url_score = calculate_url_score(
        url_results
    )


    # ========================================================
    # PHASE 7 — RISK SCORING
    # ========================================================

    risk_result = calculate_risk(

        spam_probability=spam_result[
            "spam_probability"
        ],

        phishing_score=phishing_result[
            "phishing_score"
        ],

        url_score=url_score
    )


    # ========================================================
    # PHASE 8 — SENTIMENT ANALYSIS
    # ========================================================

    sentiment_result = analyze_email_sentiment(

        subject=subject,

        body=body
    )


    # Extract emotional pressure
    pressure_result = sentiment_result[
        "emotional_pressure"
    ]


    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {

        # ----------------------------------------------------
        # Email information
        # ----------------------------------------------------

        "email": {

            "sender": sender_email,

            "subject": subject,

        },


        # ----------------------------------------------------
        # Spam result
        # ----------------------------------------------------

        "spam_detection": spam_result,


        # ----------------------------------------------------
        # Phishing result
        # ----------------------------------------------------

        "phishing_detection": phishing_result,


        # ----------------------------------------------------
        # URL result
        # ----------------------------------------------------

        "url_analysis": {

            "url_score": url_score,

            "urls": url_results,

        },


        # ----------------------------------------------------
        # Sentiment result
        # ----------------------------------------------------

        "sentiment_analysis": sentiment_result,


        # ----------------------------------------------------
        # Emotional pressure
        # ----------------------------------------------------

        "emotional_pressure": pressure_result,


        # ----------------------------------------------------
        # Overall risk
        # ----------------------------------------------------

        "overall_risk": risk_result,

    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = analyze_email(

        sender_email="security@example.com",

        subject=(
            "URGENT! Your account will be suspended!"
        ),

        body=(
            "Your account has been suspended. "
            "Click here http://example.com/login "
            "to verify your password immediately."
        )
    )


    print(
        "\n"
        + "=" * 60
    )

    print(
        "        UNIFIED EMAIL SECURITY ANALYSIS"
    )

    print(
        "=" * 60
    )


    # --------------------------------------------------------
    # Spam
    # --------------------------------------------------------

    spam = result[
        "spam_detection"
    ]

    print(
        "\nSPAM DETECTION"
    )

    print(
        "---------------"
    )

    print(
        f"Label: {spam['label']}"
    )

    print(
        f"Spam Probability: "
        f"{spam['spam_probability']}%"
    )


    # --------------------------------------------------------
    # Phishing
    # --------------------------------------------------------

    phishing = result[
        "phishing_detection"
    ]

    print(
        "\nPHISHING DETECTION"
    )

    print(
        "------------------"
    )

    print(
        f"Phishing: "
        f"{phishing['is_phishing']}"
    )

    print(
        f"Score: "
        f"{phishing['phishing_score']}"
    )

    print(
        f"Risk: "
        f"{phishing['risk_level']}"
    )


    # --------------------------------------------------------
    # URLs
    # --------------------------------------------------------

    url_data = result[
        "url_analysis"
    ]

    print(
        "\nURL ANALYSIS"
    )

    print(
        "------------"
    )

    print(
        f"URL Score: "
        f"{url_data['url_score']}"
    )

    for url in url_data["urls"]:

        print(
            f"\nURL: {url['url']}"
        )

        print(
            f"Risk: {url['risk_level']}"
        )

        print(
            f"Score: {url['risk_score']}"
        )


    # --------------------------------------------------------
    # Sentiment
    # --------------------------------------------------------

    sentiment = result[
        "sentiment_analysis"
    ]

    print(
        "\nSENTIMENT"
    )

    print(
        "---------"
    )

    print(
        f"Sentiment: "
        f"{sentiment['sentiment']['sentiment']}"
    )

    print(
        f"Compound: "
        f"{sentiment['sentiment']['compound_score']}"
    )


    # --------------------------------------------------------
    # Emotional pressure
    # --------------------------------------------------------

    pressure = result[
        "emotional_pressure"
    ]

    print(
        "\nEMOTIONAL PRESSURE"
    )

    print(
        "------------------"
    )

    print(
        f"Score: "
        f"{pressure['pressure_score']}"
    )

    print(
        f"Level: "
        f"{pressure['pressure_level']}"
    )


    # --------------------------------------------------------
    # Overall risk
    # --------------------------------------------------------

    overall = result[
        "overall_risk"
    ]

    print(
        "\nOVERALL SECURITY"
    )

    print(
        "----------------"
    )

    print(
        f"Score: "
        f"{overall['overall_score']}"
    )

    print(
        f"Risk Level: "
        f"{overall['risk_level']}"
    )

    print(
        "\nReasons:"
    )

    for reason in overall["reasons"]:

        print(
            f" - {reason}"
        )


    print(
        "\n"
        + "=" * 60
    )