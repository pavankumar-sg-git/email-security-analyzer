import re
from urllib.parse import urlparse


# ============================================================
# URL PATTERNS
# ============================================================

URL_PATTERN = re.compile(
    r"https?://[^\s]+|www\.[^\s]+",
    re.IGNORECASE
)


# ============================================================
# URL SHORTENERS
# ============================================================

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "ow.ly",
    "buff.ly",
    "cutt.ly",
    "rb.gy",
}


# ============================================================
# SUSPICIOUS KEYWORDS
# ============================================================

SUSPICIOUS_KEYWORDS = {
    "login",
    "signin",
    "verify",
    "verification",
    "secure",
    "account",
    "update",
    "password",
    "credential",
    "payment",
    "bank",
    "wallet",
    "confirm",
    "recover",
}


# ============================================================
# SUSPICIOUS FILE EXTENSIONS
# ============================================================

SUSPICIOUS_EXTENSIONS = {
    ".exe",
    ".scr",
    ".bat",
    ".cmd",
    ".msi",
    ".vbs",
    ".js",
    ".zip",
    ".rar",
}


# ============================================================
# EXTRACT URLs
# ============================================================

def extract_urls(text):
    """
    Extract HTTP, HTTPS and www URLs from text.
    """

    if not text:
        return []

    return URL_PATTERN.findall(text)


# ============================================================
# IP ADDRESS CHECK
# ============================================================

def is_ip_address(hostname):
    """
    Check whether hostname is an IPv4 address.
    """

    if not hostname:
        return False

    pattern = (
        r"^(?:\d{1,3}\.){3}\d{1,3}$"
    )

    return bool(
        re.match(pattern, hostname)
    )


# ============================================================
# ANALYZE SINGLE URL
# ============================================================

def analyze_url(url):
    """
    Analyze one URL and return a security assessment.
    """

    score = 0
    reasons = []

    original_url = url

    # --------------------------------------------------------
    # Normalize URL
    # --------------------------------------------------------

    if url.startswith("www."):
        parsed_url = urlparse(
            "http://" + url
        )
    else:
        parsed_url = urlparse(url)

    scheme = parsed_url.scheme.lower()
    hostname = parsed_url.hostname or ""
    path = parsed_url.path.lower()
    query = parsed_url.query.lower()

    full_url = url.lower()


    # --------------------------------------------------------
    # 1. HTTP check
    # --------------------------------------------------------

    if scheme == "http":

        score += 20

        reasons.append(
            "Uses HTTP instead of HTTPS"
        )


    # --------------------------------------------------------
    # 2. IP address check
    # --------------------------------------------------------

    if is_ip_address(hostname):

        score += 30

        reasons.append(
            "URL uses an IP address instead of a domain"
        )


    # --------------------------------------------------------
    # 3. URL shortener
    # --------------------------------------------------------

    if hostname in SHORTENER_DOMAINS:

        score += 25

        reasons.append(
            "URL uses a shortened link"
        )


    # --------------------------------------------------------
    # 4. Suspicious keywords
    # --------------------------------------------------------

    matched_keywords = []

    for keyword in SUSPICIOUS_KEYWORDS:

        if keyword in full_url:

            matched_keywords.append(
                keyword
            )


    if matched_keywords:

        score += min(
            len(matched_keywords) * 10,
            30
        )

        reasons.append(
            "Contains suspicious keywords: "
            + ", ".join(matched_keywords)
        )


    # --------------------------------------------------------
    # 5. @ symbol
    # --------------------------------------------------------

    if "@" in url:

        score += 25

        reasons.append(
            "URL contains @ symbol"
        )


    # --------------------------------------------------------
    # 6. Very long URL
    # --------------------------------------------------------

    if len(url) > 100:

        score += 10

        reasons.append(
            "URL is unusually long"
        )


    # --------------------------------------------------------
    # 7. Too many subdomains
    # --------------------------------------------------------

    if hostname:

        parts = hostname.split(".")

        # Example:
        # login.verify.account.example.com

        if len(parts) >= 5:

            score += 15

            reasons.append(
                "URL contains many subdomains"
            )


    # --------------------------------------------------------
    # 8. Suspicious file extension
    # --------------------------------------------------------

    for extension in SUSPICIOUS_EXTENSIONS:

        if path.endswith(extension):

            score += 30

            reasons.append(
                f"URL points to suspicious file type: "
                f"{extension}"
            )

            break


    # --------------------------------------------------------
    # 9. URL contains encoded characters
    # --------------------------------------------------------

    if "%" in url:

        score += 5

        reasons.append(
            "URL contains encoded characters"
        )


    # --------------------------------------------------------
    # Normalize score
    # --------------------------------------------------------

    score = min(
        score,
        100
    )


    # --------------------------------------------------------
    # Risk level
    # --------------------------------------------------------

    if score >= 70:

        risk_level = "CRITICAL"

    elif score >= 50:

        risk_level = "HIGH"

    elif score >= 30:

        risk_level = "MEDIUM"

    else:

        risk_level = "LOW"


    return {

        "url": original_url,

        "is_suspicious": score >= 30,

        "risk_score": score,

        "risk_level": risk_level,

        "reasons": reasons,

        "domain": hostname,

        "scheme": scheme,

    }


# ============================================================
# ANALYZE MULTIPLE URLs
# ============================================================

def analyze_urls(text):
    """
    Extract and analyze every URL in the text.
    """

    urls = extract_urls(text)

    results = []

    for url in urls:

        results.append(
            analyze_url(url)
        )

    return results


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    test_urls = [

        "http://example.com/login",

        "https://example.com/blog",

        "https://bit.ly/abc123",

        "http://192.168.1.100/login",

        "https://secure-account.example.com/verify",

    ]


    print(
        "\nURL SECURITY ANALYZER"
    )

    print(
        "======================"
    )


    for url in test_urls:

        result = analyze_url(url)

        print(
            f"\nURL: {url}"
        )

        print(
            f"Risk Score: {result['risk_score']}"
        )

        print(
            f"Risk Level: {result['risk_level']}"
        )

        print(
            f"Suspicious: {result['is_suspicious']}"
        )

        print(
            f"Reasons: {result['reasons']}"
        )