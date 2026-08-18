import os
import joblib

from .preprocessing import preprocess_email


# --------------------------------------------------
# Paths
# --------------------------------------------------

ML_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    ML_DIR,
    "model.pkl"
)

VECTORIZER_PATH = os.path.join(
    ML_DIR,
    "vectorizer.pkl"
)


# --------------------------------------------------
# Load model and vectorizer
# --------------------------------------------------

model = joblib.load(MODEL_PATH)
vectorizer = joblib.load(VECTORIZER_PATH)


# --------------------------------------------------
# Prediction function
# --------------------------------------------------

def predict_spam(
    sender_email="",
    subject="",
    body=""
):
    """
    Predict whether an email is spam or ham.
    """

    # Preprocess email
    cleaned_text = preprocess_email(
        sender_email=sender_email,
        subject=subject,
        body=body
    )

    # Convert text to TF-IDF
    features = vectorizer.transform([cleaned_text])

    # Prediction
    prediction = model.predict(features)[0]

    # Probability
    probabilities = model.predict_proba(features)[0]

    ham_probability = probabilities[0]
    spam_probability = probabilities[1]

    if prediction == 1:
        label = "SPAM"
    else:
        label = "HAM"

    return {
        "label": label,
        "spam_probability": round(
            float(spam_probability) * 100,
            2
        ),
        "ham_probability": round(
            float(ham_probability) * 100,
            2
        ),
        "cleaned_text": cleaned_text,
    }


# --------------------------------------------------
# Test
# --------------------------------------------------

if __name__ == "__main__":

    result = predict_spam(
        subject="Congratulations! You won a free prize!",
        body="Click here to claim your reward immediately."
    )

    print("\nPrediction Result:")
    print(result)