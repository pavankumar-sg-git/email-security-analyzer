import re

from nltk.sentiment import SentimentIntensityAnalyzer


# ============================================================
# VADER SENTIMENT ANALYZER
# ============================================================

_analyzer = SentimentIntensityAnalyzer()


# ============================================================
# EMOTIONAL PRESSURE PATTERNS
# ============================================================

PRESSURE_PATTERNS = {

    "urgency": [
        r"\burgent\b",
        r"\bimmediately\b",
        r"\bact now\b",
        r"\bright now\b",
        r"\bas soon as possible\b",
        r"\baction required\b",
        r"\bdo not delay\b",
    ],

    "fear": [
        r"\bsuspended\b",
        r"\blocked\b",
        r"\bdisabled\b",
        r"\bterminated\b",
        r"\bclosed\b",
        r"\blost access\b",
        r"\bsecurity alert\b",
        r"\bunauthorized\b",
    ],

    "threat": [
        r"\byou will lose\b",
        r"\byour account will be\b",
        r"\bwill be suspended\b",
        r"\bwill be blocked\b",
        r"\blegal action\b",
        r"\bpenalty\b",
        r"\bfine\b",
    ],

    "reward": [
        r"\byou won\b",
        r"\bwinner\b",
        r"\bfree prize\b",
        r"\bclaim your reward\b",
        r"\bclaim your prize\b",
        r"\bcongratulations\b",
        r"\byou have been selected\b",
    ],
}


# ============================================================
# SENTIMENT ANALYSIS
# ============================================================

def analyze_sentiment(text):
    """
    Analyze sentiment using NLTK VADER.
    """

    if not text:
        return {
            "sentiment": "NEUTRAL",
            "compound_score": 0.0,
            "positive": 0.0,
            "negative": 0.0,
            "neutral": 1.0,
        }


    scores = _analyzer.polarity_scores(text)

    compound = scores["compound"]


    if compound >= 0.05:

        sentiment = "POSITIVE"

    elif compound <= -0.05:

        sentiment = "NEGATIVE"

    else:

        sentiment = "NEUTRAL"


    return {

        "sentiment": sentiment,

        "compound_score": round(
            compound,
            4
        ),

        "positive": round(
            scores["pos"],
            4
        ),

        "negative": round(
            scores["neg"],
            4
        ),

        "neutral": round(
            scores["neu"],
            4
        ),

    }


# ============================================================
# EMOTIONAL PRESSURE ANALYSIS
# ============================================================

def analyze_emotional_pressure(text):
    """
    Detect urgency, fear, threats and reward manipulation.
    """

    if not text:

        return {

            "pressure_score": 0,

            "pressure_level": "LOW",

            "categories": [],

            "reasons": [],

        }


    text = text.lower()

    score = 0

    categories = []

    reasons = []


    # --------------------------------------------------------
    # Check each pressure category
    # --------------------------------------------------------

    for category, patterns in PRESSURE_PATTERNS.items():

        found = False

        for pattern in patterns:

            if re.search(
                pattern,
                text,
                re.IGNORECASE
            ):

                found = True
                break


        if found:

            categories.append(
                category
            )

            score += 20

            readable_category = (
                category
                .replace("_", " ")
                .title()
            )

            reasons.append(
                f"{readable_category} language detected"
            )


    # --------------------------------------------------------
    # Excessive exclamation marks
    # --------------------------------------------------------

    exclamation_count = text.count("!")

    if exclamation_count >= 3:

        score += 10

        reasons.append(
            "Excessive exclamation marks detected"
        )


    # --------------------------------------------------------
    # Excessive uppercase text
    # --------------------------------------------------------

    letters = [
        character
        for character in text
        if character.isalpha()
    ]

    if letters:

        uppercase_letters = [
            character
            for character in letters
            if character.isupper()
        ]

        uppercase_ratio = (
            len(uppercase_letters)
            / len(letters)
        )

        if uppercase_ratio >= 0.40:

            score += 10

            reasons.append(
                "Excessive uppercase text detected"
            )


    # --------------------------------------------------------
    # Normalize score
    # --------------------------------------------------------

    score = min(
        score,
        100
    )


    # --------------------------------------------------------
    # Pressure level
    # --------------------------------------------------------

    if score >= 70:

        pressure_level = "HIGH"

    elif score >= 40:

        pressure_level = "MEDIUM"

    else:

        pressure_level = "LOW"


    return {

        "pressure_score": score,

        "pressure_level": pressure_level,

        "categories": categories,

        "reasons": reasons,

    }


# ============================================================
# COMPLETE ANALYSIS
# ============================================================

def analyze_email_sentiment(
    subject="",
    body=""
):
    """
    Perform both sentiment and emotional pressure analysis.
    """

    text = f"{subject} {body}".strip()


    sentiment_result = analyze_sentiment(
        text
    )

    pressure_result = analyze_emotional_pressure(
        text
    )


    return {

        "sentiment": sentiment_result,

        "emotional_pressure": pressure_result,

    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    subject = (
        "URGENT! Your account will be suspended!"
    )

    body = (
        "Act immediately! "
        "Click here to verify your password. "
        "You will lose access if you do not act now!"
    )


    result = analyze_email_sentiment(
        subject=subject,
        body=body
    )


    print(
        "\nSENTIMENT & EMOTIONAL PRESSURE"
    )

    print(
        "================================"
    )


    print(
        "\nSentiment:"
    )

    for key, value in result["sentiment"].items():

        print(
            f"{key}: {value}"
        )


    print(
        "\nEmotional Pressure:"
    )

    for key, value in result[
        "emotional_pressure"
    ].items():

        print(
            f"{key}: {value}"
        )