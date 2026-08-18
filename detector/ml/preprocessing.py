import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
def _ensure_nltk_data():
    resources = {
        "corpora/stopwords": "stopwords",
        "corpora/wordnet": "wordnet",
        "corpora/omw-1.4": "omw-1.4",
        "tokenizers/punkt_tab": "punkt_tab",
    }

    missing = []

    for path, package in resources.items():

        try:

            nltk.data.find(path)

        except LookupError:

            missing.append(package)

    if missing:

        print(
            "WARNING: Missing NLTK resources: "
            + ", ".join(missing)
        )


# Check resources without downloading
_ensure_nltk_data()
try:

    _STOPWORDS = set(
        stopwords.words("english")
    )

except LookupError:

    _STOPWORDS = set()


_LEMMATIZER = WordNetLemmatizer()

_URL_PATTERN = re.compile(
    r"https?://\S+|www\.\S+",
    re.IGNORECASE
)


# Email addresses
_EMAIL_PATTERN = re.compile(
    r"\S+@\S+\.\S+",
    re.IGNORECASE
)


# HTML tags
_HTML_TAG_PATTERN = re.compile(
    r"<.*?>"
)


# Keep only alphabetic characters and spaces
_NON_ALPHA_PATTERN = re.compile(
    r"[^a-zA-Z\s]"
)


# Multiple spaces
_MULTI_SPACE_PATTERN = re.compile(
    r"\s+"
)


# ============================================================
# SECURITY SIGNAL WORDS
# ============================================================

SIGNAL_WORDS = {
    "urgent",
    "verify",
    "suspended",
    "click",
    "confirm",
    "password",
    "claim",
    "reward",
    "update",
    "payment",
    "account",
    "immediately",
    "winner",
    "free",
    "limited",
    "act now",
    "congratulations",
}


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_text(text, keep_placeholders=True):
    """
    Clean raw email text.

    Steps:

    1. Lowercase
    2. Remove HTML tags
    3. Replace URLs
    4. Replace email addresses
    5. Remove punctuation and numbers
    6. Remove extra spaces
    """

    if not text:

        return ""


    # --------------------------------------------------------
    # Convert to string
    # --------------------------------------------------------

    text = str(text)


    # --------------------------------------------------------
    # Lowercase
    # --------------------------------------------------------

    text = text.lower()


    # --------------------------------------------------------
    # Remove HTML
    # --------------------------------------------------------

    text = _HTML_TAG_PATTERN.sub(
        " ",
        text
    )


    # --------------------------------------------------------
    # URLs and email addresses
    # --------------------------------------------------------

    if keep_placeholders:

        text = _URL_PATTERN.sub(
            " urltoken ",
            text
        )

        text = _EMAIL_PATTERN.sub(
            " emailtoken ",
            text
        )

    else:

        text = _URL_PATTERN.sub(
            " ",
            text
        )

        text = _EMAIL_PATTERN.sub(
            " ",
            text
        )


    # --------------------------------------------------------
    # Remove punctuation and numbers
    # --------------------------------------------------------

    text = _NON_ALPHA_PATTERN.sub(
        " ",
        text
    )


    # --------------------------------------------------------
    # Remove multiple spaces
    # --------------------------------------------------------

    text = _MULTI_SPACE_PATTERN.sub(
        " ",
        text
    ).strip()


    return text


# ============================================================
# TOKENIZATION
# ============================================================

def tokenize(text):
    """
    Convert cleaned text into individual tokens.
    """

    if not text:

        return []

    try:

        return word_tokenize(text)

    except LookupError as error:

        raise RuntimeError(
            "NLTK tokenizer data is missing. "
            "Run: python -c "
            "\"import nltk; "
            "nltk.download('punkt_tab')\""
        ) from error


# ============================================================
# REMOVE STOPWORDS
# ============================================================

def remove_stopwords(tokens):
    """
    Remove common English stopwords.
    """

    if not tokens:

        return []


    if not _STOPWORDS:

        raise RuntimeError(
            "NLTK stopwords data is missing. "
            "Run: python -c "
            "\"import nltk; "
            "nltk.download('stopwords')\""
        )


    return [
        token
        for token in tokens
        if token not in _STOPWORDS
        and len(token) > 1
    ]


# ============================================================
# LEMMATIZATION
# ============================================================

def lemmatize(tokens):
    """
    Convert words to their dictionary/base form.
    """

    if not tokens:

        return []


    try:

        return [
            _LEMMATIZER.lemmatize(token)
            for token in tokens
        ]

    except LookupError as error:

        raise RuntimeError(
            "NLTK WordNet data is missing. "
            "Run: python -c "
            "\"import nltk; "
            "nltk.download('wordnet')\""
        ) from error


# ============================================================
# COMPLETE PREPROCESSING
# ============================================================

def preprocess(
    text,
    keep_placeholders=True
):
    """
    Complete preprocessing pipeline.

    clean
        ↓
    tokenize
        ↓
    remove stopwords
        ↓
    lemmatize
        ↓
    return cleaned string
    """

    cleaned = clean_text(
        text,
        keep_placeholders=keep_placeholders
    )


    if not cleaned:

        return ""


    tokens = tokenize(
        cleaned
    )


    tokens = remove_stopwords(
        tokens
    )


    tokens = lemmatize(
        tokens
    )


    return " ".join(
        tokens
    )


# ============================================================
# EMAIL PREPROCESSING
# ============================================================

def preprocess_email(
    sender_email="",
    subject="",
    body=""
):
    """
    Convenience function for email analysis.

    Combines subject and body and applies preprocessing.

    Sender email is intentionally not included in the ML text
    because the spam model was trained primarily on email content.
    """

    combined = (
        f"{subject} {body}"
    )


    return preprocess(
        combined
    )


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    test_subject = (
        "Congratulations!"
    )

    test_body = (
        "You won a free prize! "
        "Click here http://example.com "
        "to claim your reward immediately."
    )


    result = preprocess_email(
        subject=test_subject,
        body=test_body
    )


    print(
        "\nPREPROCESSING TEST"
    )

    print(
        "=================="
    )

    print(
        "Original:"
    )

    print(
        test_subject
    )

    print(
        test_body
    )

    print(
        "\nProcessed:"
    )

    print(
        result
    )