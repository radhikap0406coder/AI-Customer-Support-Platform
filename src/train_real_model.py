
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Load prepared dataset
df = pd.read_csv("data/english_tickets_processed.csv")

X = df["text"]
y = df["queue"]

# 2. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

# 3. Create ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        stop_words="english"
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# 4. Train model
model.fit(X_train, y_train)

print("\nModel training completed!")

# 5. Predict test data
y_pred = model.predict(X_test)

# 6. Evaluate model
print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 7. Save model
joblib.dump(model, "models/ticket_classifier_real.pkl")

print("\nReal dataset model saved successfully!")

# 8. Test a new complaint
new_complaint = """
I was charged twice for my recent purchase.
Please help me get my extra payment refunded.
"""

prediction = model.predict([new_complaint])

print("\nNew Complaint:", new_complaint)
print("Predicted Department:", prediction[0])
