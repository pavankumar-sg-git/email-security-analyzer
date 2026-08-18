import os
import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
)

from .preprocessing import preprocess


# --------------------------------------------------
# Paths
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATASET_PATH = os.path.join(
    BASE_DIR,
    "datasets",
    "spam.csv"
)

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "model.pkl"
)

VECTORIZER_PATH = os.path.join(
    os.path.dirname(__file__),
    "vectorizer.pkl"
)


# --------------------------------------------------
# Load dataset
# --------------------------------------------------

print("Loading dataset...")

df = pd.read_csv(DATASET_PATH)

print("Dataset shape:", df.shape)
print("Columns:", df.columns.tolist())


# --------------------------------------------------
# Detect dataset columns
# --------------------------------------------------

# Common formats:
# label, text
# v1, v2

if "label" in df.columns and "message" in df.columns:
    label_column = "label"
    text_column = "message"

elif "label" in df.columns and "text" in df.columns:
    label_column = "label"
    text_column = "text"

elif "v1" in df.columns and "v2" in df.columns:
    label_column = "v1"
    text_column = "v2"

else:
    raise ValueError(
        f"Could not identify label/text columns. "
        f"Found columns: {df.columns.tolist()}"
    )

# --------------------------------------------------
# Clean dataset
# --------------------------------------------------

df = df[[label_column, text_column]].dropna()

df[label_column] = df[label_column].astype(str).str.lower()
df[text_column] = df[text_column].astype(str)

# Convert spam/ham to 1/0
df["target"] = df[label_column].map({
    "spam": 1,
    "ham": 0
})

# Remove unknown labels
df = df.dropna(subset=["target"])

print("\nClass distribution:")
print(df[label_column].value_counts())


# --------------------------------------------------
# Preprocess text
# --------------------------------------------------

print("\nPreprocessing emails...")

df["clean_text"] = df[text_column].apply(preprocess)

print("Preprocessing completed.")


# --------------------------------------------------
# Features and target
# --------------------------------------------------

X = df["clean_text"]
y = df["target"].astype(int)


# --------------------------------------------------
# Train / test split
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# --------------------------------------------------
# TF-IDF
# --------------------------------------------------

print("\nCreating TF-IDF features...")

vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2),
    sublinear_tf=True
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)


# --------------------------------------------------
# Train Naive Bayes
# --------------------------------------------------

print("Training Multinomial Naive Bayes...")

model = MultinomialNB()

model.fit(X_train_tfidf, y_train)


# --------------------------------------------------
# Evaluation
# --------------------------------------------------

y_pred = model.predict(X_test_tfidf)

accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, zero_division=0)
recall = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)

print("\n==============================")
print("MODEL PERFORMANCE")
print("==============================")

print(f"Accuracy : {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall   : {recall:.4f}")
print(f"F1 Score : {f1:.4f}")

print("\nClassification Report:")
print(classification_report(
    y_test,
    y_pred,
    target_names=["Ham", "Spam"],
    zero_division=0
))


# --------------------------------------------------
# Save model
# --------------------------------------------------

joblib.dump(model, MODEL_PATH)
joblib.dump(vectorizer, VECTORIZER_PATH)

print("\n==============================")
print("FILES SAVED")
print("==============================")

print("Model     :", MODEL_PATH)
print("Vectorizer:", VECTORIZER_PATH)

print("\nTraining completed successfully!")