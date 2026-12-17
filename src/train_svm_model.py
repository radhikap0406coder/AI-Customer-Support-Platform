
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report

# 1. Load dataset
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

# 3. Create Linear SVM pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=10000,
        ngram_range=(1, 2),
        stop_words="english"
    )),
    ("classifier", LinearSVC(
        class_weight="balanced",
        random_state=42
    ))
])

# 4. Train model
print("Training Linear SVM...")
model.fit(X_train, y_train)

# 5. Make predictions
y_pred = model.predict(X_test)

# 6. Evaluate model
print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# 7. Save model
joblib.dump(model, "models/ticket_classifier_svm.pkl")

print("\nLinear SVM model saved successfully!")

# 8. Test a new complaint
new_ticket = [
    "I was charged twice for my recent purchase. "
    "Please refund my extra payment."
]

print("\nPrediction:", model.predict(new_ticket)[0])
