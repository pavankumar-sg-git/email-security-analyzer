from typing import Dict


# ============================================================
# RISK SCORING ENGINE
# ============================================================

def calculate_risk(
    spam_probability=0,
    phishing_score=0,
    url_score=0
):
    """
    Combine spam, phishing and URL signals
    into one overall security score.

    Weights:

    Spam      = 30%
    Phishing  = 40%
    URL       = 30%
    """

    # --------------------------------------------------------
    # Normalize values
    # --------------------------------------------------------

    spam_probability = max(
        0,
        min(float(spam_probability), 100)
    )

    phishing_score = max(
        0,
        min(float(phishing_score), 100)
    )

    url_score = max(
        0,
        min(float(url_score), 100)
    )


    # --------------------------------------------------------
    # Weighted score
    # --------------------------------------------------------

    overall_score = (
        (spam_probability * 0.30)
        +
        (phishing_score * 0.40)
        +
        (url_score * 0.30)
    )


    overall_score = round(
        overall_score,
        2
    )


    # --------------------------------------------------------
    # Determine risk level
    # --------------------------------------------------------

    if overall_score >= 75:

        risk_level = "CRITICAL"

    elif overall_score >= 50:

        risk_level = "HIGH"

    elif overall_score >= 30:

        risk_level = "MEDIUM"

    else:

        risk_level = "LOW"


    # --------------------------------------------------------
    # Generate explanation
    # --------------------------------------------------------

    reasons = []


    if spam_probability >= 70:

        reasons.append(
            "Email has a high spam probability"
        )

    elif spam_probability >= 40:

        reasons.append(
            "Email has a moderate spam probability"
        )


    if phishing_score >= 70:

        reasons.append(
            "Strong phishing indicators detected"
        )

    elif phishing_score >= 40:

        reasons.append(
            "Phishing indicators detected"
        )


    if url_score >= 70:

        reasons.append(
            "URL has a high security risk"
        )

    elif url_score >= 30:

        reasons.append(
            "URL has suspicious characteristics"
        )


    # --------------------------------------------------------
    # Return final result
    # --------------------------------------------------------

    return {

        "overall_score": overall_score,

        "risk_level": risk_level,

        "spam_probability": round(
            spam_probability,
            2
        ),

        "phishing_score": round(
            phishing_score,
            2
        ),

        "url_score": round(
            url_score,
            2
        ),

        "reasons": reasons,

    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = calculate_risk(

        spam_probability=89.93,

        phishing_score=55,

        url_score=30

    )


    print(
        "\nFINAL EMAIL RISK"
    )

    print(
        "================="
    )


    for key, value in result.items():

        print(
            f"{key}: {value}"
        )