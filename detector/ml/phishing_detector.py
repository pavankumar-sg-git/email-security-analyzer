import re

PHISHING_PATTERNS = {

    "urgent_language": [
        r"\burgent\b",
        r"\bimmediately\b",
        r"\bact now\b",
        r"\baction required\b",
        r"\bwithin \d+ hours?\b",
        r"\bwithin \d+ minutes?\b",
    ],

    "account_threat": [
        r"account.*suspend",
        r"account.*block",
        r"account.*close",
        r"account.*disable",
        r"account.*locked",
        r"verify.*account",
        r"confirm.*account",
    ],

    "credential_request": [
        r"enter.*password",
        r"provide.*password",
        r"confirm.*password",
        r"verify.*password",
        r"enter.*username",
        r"enter.*credential",
        r"login.*account",
        r"verify.*identity",
    ],

    "financial_request": [
        r"credit card",
        r"debit card",
        r"bank account",
        r"banking details",
        r"payment details",
        r"card number",
        r"cvv",
        r"otp",
        r"one time password",
    ],

    "suspicious_action": [
        r"click here",
        r"click the link",
        r"click below",
        r"verify now",
        r"login now",
        r"update your account",
        r"confirm now",
    ],

    "reward_scam": [
        r"you won",
        r"winner",
        r"claim your prize",
        r"claim your reward",
        r"free prize",
        r"congratulations",
        r"you have been selected",
    ],
}


URL_PATTERN = re.compile(
    r"https?://[^\s]+|www\.[^\s]+",
    re.IGNORECASE
)


SUSPICIOUS_URL_PATTERNS = [

    r"http://",

    # URL shorteners
    r"bit\.ly",
    r"tinyurl\.com",
    r"t\.co/",
    r"goo\.gl",
    r"is\.gd",

    # Suspicious keywords
    r"login",
    r"verify",
    r"secure",
    r"account",
    r"update",
]


def detect_phishing(
    sender_email="",
    subject="",
    body=""
):
    """
    Analyze an email for phishing indicators.

    Returns:
        dictionary containing:

        - is_phishing
        - phishing_score
        - risk_level
        - reasons
        - matched_categories
        - urls
        - suspicious_urls
    """

    # Combine all email fields
    text = f"{sender_email} {subject} {body}".lower()

    score = 0

    reasons = []

    matched_categories = []


    
    for category, patterns in PHISHING_PATTERNS.items():

        category_found = False


        for pattern in patterns:

            if re.search(
                pattern,
                text,
                re.IGNORECASE
            ):

                # Add 10 points for each category
                score += 10

                category_found = True


                if category not in matched_categories:

                    matched_categories.append(
                        category
                    )


                # One match per category is enough
                break


        
        if category_found:

            readable_category = category.replace(
                "_",
                " "
            ).title()


            # Fix "Suspicious suspicious action detected"
            if category == "suspicious_action":

                reasons.append(
                    "Suspicious action detected"
                )

            else:

                reasons.append(
                    f"Suspicious "
                    f"{readable_category.lower()} detected"
                )

    urls = URL_PATTERN.findall(text)

    suspicious_urls = []
    for url in urls:

        for pattern in SUSPICIOUS_URL_PATTERNS:

            if re.search(
                pattern,
                url,
                re.IGNORECASE
            ):

                # Add 15 points
                score += 15


                suspicious_urls.append(
                    url
                )


                reasons.append(
                    f"Suspicious URL detected: {url}"
                )


                # Don't count same URL multiple times
                break

    if len(urls) >= 3:

        score += 10

        reasons.append(
            "Email contains multiple URLs"
        )

    score = min(
        score,
        100
    )

    if score >= 70:

        risk_level = "CRITICAL"

        is_phishing = True


    elif score >= 50:

        risk_level = "HIGH"

        is_phishing = True


    elif score >= 30:

        risk_level = "MEDIUM"

        is_phishing = False


    else:

        risk_level = "LOW"

        is_phishing = False
    return {

        "is_phishing": is_phishing,

        "phishing_score": score,

        "risk_level": risk_level,

        "reasons": reasons,

        "matched_categories": matched_categories,

        "urls": urls,

        "suspicious_urls": suspicious_urls,

    }


if __name__ == "__main__":

    result = detect_phishing(

        sender_email="security@example.com",

        subject=(
            "Urgent! Your account "
            "will be suspended"
        ),

        body=(
            "Your account has been suspended. "
            "Click here http://example.com/login "
            "to verify your password immediately."
        )
    )


    print(
        "\nPhishing Detection Result"
    )

    print(
        "=========================="
    )


    for key, value in result.items():

        print(
            f"{key}: {value}"
        )